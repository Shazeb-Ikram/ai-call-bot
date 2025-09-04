import csv
import json
from collections import Counter
from pathlib import Path

import gspread
from google.oauth2.service_account import Credentials

from phase_h_config import (
    LOGS_DIR,
    SERVICE_ACCOUNT_FILE,
    SPREADSHEET_TITLE,
    SUMMARY_SHEET_NAME,
    TIMEZONE,
)
from zoneinfo import ZoneInfo
from datetime import datetime


SUMMARY_HEADERS = [
    "date","total_events","NEW","CALLED","FOLLOW_UP","NO_ANSWER","NOT_INTERESTED","per_agent_json"
]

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

def today_ymd():
    tz = ZoneInfo(TIMEZONE)
    return datetime.now(tz).strftime("%Y-%m-%d")

def csv_path_for(date_ymd):
    return LOGS_DIR / f"events_{date_ymd}.csv"

def make_summary_for(date_ymd=None):
    if not date_ymd:
        date_ymd = today_ymd()

    path = csv_path_for(date_ymd)
    if not path.exists():
        return None

    status_counter = Counter()
    agent_counter = Counter()
    total = 0

    with path.open(newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            total += 1
            status = (row.get("status") or "").strip()
            agent = (row.get("agent") or "").strip()
            if status:
                status_counter[status] += 1
            if agent:
                agent_counter[agent] += 1

    result = {
        "date": date_ymd,
        "total_events": total,
        "NEW": status_counter.get("NEW", 0),
        "CALLED": status_counter.get("CALLED", 0),
        "FOLLOW_UP": status_counter.get("FOLLOW_UP", 0),
        "NO_ANSWER": status_counter.get("NO_ANSWER", 0),
        "NOT_INTERESTED": status_counter.get("NOT_INTERESTED", 0),
        "per_agent_json": json.dumps(agent_counter, ensure_ascii=False),
    }
    return result

def append_summary_to_sheet(summary_row):
    if not summary_row:
        return False
    ss = _open_spreadsheet()
    ws = _get_or_create_worksheet(ss, SUMMARY_SHEET_NAME, rows=1, cols=len(SUMMARY_HEADERS), headers=SUMMARY_HEADERS)
    values = [summary_row.get(h, "") for h in SUMMARY_HEADERS]
    ws.append_row(values, value_input_option="USER_ENTERED")
    return True


if __name__ == "__main__":
    summary = make_summary_for()
    ok = append_summary_to_sheet(summary)
    if ok:
        print("Daily summary appended.")
    else:
        print("No events for today; nothing to summarize.")
