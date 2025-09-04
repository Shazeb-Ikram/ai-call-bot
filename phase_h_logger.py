import csv
import json
from datetime import datetime
from pathlib import Path

import gspread
from google.oauth2.service_account import Credentials

from phase_h_config import (
    LOGS_DIR,
    SERVICE_ACCOUNT_FILE,
    SPREADSHEET_TITLE,
    MASTER_SHEET_NAME,
    EVENTS_SHEET_NAME,
    TIMEZONE,
)
from zoneinfo import ZoneInfo


# ---------- Time helpers ----------
def now_ts():
    tz = ZoneInfo(TIMEZONE)
    return datetime.now(tz).isoformat(timespec="seconds")

def today_ymd():
    tz = ZoneInfo(TIMEZONE)
    return datetime.now(tz).strftime("%Y-%m-%d")


# ---------- Google Sheets client ----------
def _gc():
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=scopes)
    return gspread.authorize(creds)

def _open_spreadsheet():
    return _gc().open(SPREADSHEET_TITLE)

def _get_or_create_worksheet(spreadsheet, title, rows=1, cols=20, headers=None):
    try:
        ws = spreadsheet.worksheet(title)
    except gspread.WorksheetNotFound:
        ws = spreadsheet.add_worksheet(title=title, rows=str(rows), cols=str(cols))
        if headers:
            ws.update(f"A1:{chr(64+len(headers))}1", [headers])
    return ws


# ---------- CSV logging ----------
CSV_HEADERS = [
    "timestamp","lead_id","agent","event","status","notes","meta_json"
]

def _csv_path_for_today():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    return LOGS_DIR / f"events_{today_ymd()}.csv"

def _append_to_csv(row_dict):
    path = _csv_path_for_today()
    file_exists = path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        if not file_exists:
            w.writeheader()
        w.writerow(row_dict)


# ---------- Event logging to Sheets ----------
EVENTS_HEADERS = CSV_HEADERS  # keep them identical

def _append_to_events_sheet(spreadsheet, row_dict):
    ws = _get_or_create_worksheet(spreadsheet, EVENTS_SHEET_NAME, rows=1, cols=10, headers=EVENTS_HEADERS)
    values = [row_dict.get(h, "") for h in EVENTS_HEADERS]
    ws.append_row(values, value_input_option="USER_ENTERED")


# ---------- Master update ----------
def _safe_headers(ws):
    headers = ws.row_values(1)
    return [h.strip() for h in headers]

def _col_index(headers, name):
    return headers.index(name) + 1

def _find_row_by_value(ws, col_index, value):
    col_vals = ws.col_values(col_index)
    for i, v in enumerate(col_vals, start=1):
        if v == value:
            return i
    return None

def _increment_attempts(current):
    try:
        return str(int(current) + 1)
    except:
        return "1"

def update_master_status(spreadsheet, lead_id, agent, status, notes):
    try:
        ws = spreadsheet.worksheet(MASTER_SHEET_NAME)
    except gspread.WorksheetNotFound:
        raise RuntimeError(f'Master sheet "{MASTER_SHEET_NAME}" not found in "{SPREADSHEET_TITLE}".')

    headers = _safe_headers(ws)
    required = ["timestamp","lead_id","name","phone","city","category","agent","status","notes","last_call_at","attempts"]
    for r in required:
        if r not in headers:
            raise RuntimeError(f'Master sheet missing required column: {r}')

    idx_lead   = _col_index(headers, "lead_id")
    idx_agent  = _col_index(headers, "agent")
    idx_status = _col_index(headers, "status")
    idx_notes  = _col_index(headers, "notes")
    idx_last   = _col_index(headers, "last_call_at")
    idx_atmpt  = _col_index(headers, "attempts")

    row = _find_row_by_value(ws, idx_lead, lead_id)
    if not row:
        now = now_ts()
        values = []
        for h in headers:
            if h == "timestamp":
                values.append(now)
            elif h == "lead_id":
                values.append(lead_id)
            elif h == "agent":
                values.append(agent)
            elif h == "status":
                values.append(status)
            elif h == "notes":
                values.append(notes or "")
            elif h == "last_call_at":
                values.append(now)
            elif h == "attempts":
                values.append("1")
            else:
                values.append("")
        ws.append_row(values, value_input_option="USER_ENTERED")
    else:
        now = now_ts()
        current_attempts = ws.cell(row, idx_atmpt).value or "0"
        new_attempts = _increment_attempts(current_attempts)

        ws.batch_update([
            {"range": gspread.utils.rowcol_to_a1(row, idx_agent),  "values": [[agent]]},
            {"range": gspread.utils.rowcol_to_a1(row, idx_status), "values": [[status]]},
            {"range": gspread.utils.rowcol_to_a1(row, idx_notes),  "values": [[notes or ""]]},
            {"range": gspread.utils.rowcol_to_a1(row, idx_last),   "values": [[now]]},
            {"range": gspread.utils.rowcol_to_a1(row, idx_atmpt),  "values": [[new_attempts]]},
        ])


# ---------- Public API ----------
def log_event(lead_id, agent, event, status=None, notes=None, meta=None):
    ts = now_ts()
    row = {
        "timestamp": ts,
        "lead_id": str(lead_id),
        "agent": agent or "",
        "event": event,
        "status": status or "",
        "notes": notes or "",
        "meta_json": json.dumps(meta or {}, ensure_ascii=False),
    }

    _append_to_csv(row)

    ss = _open_spreadsheet()
    _append_to_events_sheet(ss, row)
    if status:
        update_master_status(ss, str(lead_id), agent or "", status, notes or "")

    return row
