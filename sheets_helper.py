"""
sheets_helper.py — Google Sheets helper functions
"""

import os
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# --- Setup ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDS_FILE = os.path.join(BASE_DIR, "creds", "service_account.json")

scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, scope)
client = gspread.authorize(creds)

# Change this if your sheet name changes
SHEET_NAME = "AI_Call_Bot_Master"
sheet = client.open(SHEET_NAME).sheet1

# --- Column names (used in Phase C and beyond) ---
COLS = [
    "timestamp",
    "lead_id",
    "name",
    "phone",
    "city",
    "category",
    "agent",
    "status",
    "notes",
    "last_call_at",
    "attempts",
]


# --- Core accessors ---
def get_sheet():
    """Return the main worksheet object."""
    return sheet


def get_sheet_headers():
    """Return the header row of the sheet."""
    return sheet.row_values(1)


def get_all_leads():
    """
    Return all leads as list of dicts.
    Uses header row as keys.
    """
    rows = sheet.get_all_records()
    return rows


def append_lead(lead_dict):
    """
    Append a new lead (dict must match headers).
    """
    values = [lead_dict.get(h, "") for h in get_sheet_headers()]
    sheet.append_row(values)


def update_lead_status(lead_id, new_status):
    """
    Find a lead by lead_id and update its status.
    """
    cell = sheet.find(str(lead_id))
    if not cell:
        return False
    row_idx = cell.row
    headers = get_sheet_headers()
    if "status" not in [h.lower() for h in headers]:
        raise Exception("No 'status' column found in sheet")
    status_col = headers.index("status") + 1
    sheet.update_cell(row_idx, status_col, new_status)
    return True


def update_lead_notes(lead_id, notes):
    """
    Find a lead by lead_id and update its notes.
    """
    cell = sheet.find(str(lead_id))
    if not cell:
        return False
    row_idx = cell.row
    headers = get_sheet_headers()
    if "notes" not in [h.lower() for h in headers]:
        raise Exception("No 'notes' column found in sheet")
    notes_col = headers.index("notes") + 1
    sheet.update_cell(row_idx, notes_col, notes)
    return True
def take_next_lead():
    """
    Find and lock the next NEW lead (or one with empty status).
    Marks it as IN_PROGRESS and returns the lead dict.
    Returns None if no leads are available.
    """
    headers = get_sheet_headers()
    rows = sheet.get_all_records()

    if "status" not in [h.lower() for h in headers]:
        raise Exception("No 'status' column found in sheet")
    status_col = headers.index("status") + 1

    for idx, row in enumerate(rows, start=2):  # start=2 because row 1 is headers
        status = str(row.get("status", "")).strip().upper()
        if status in ("", "NEW"):
            # Lock it by marking as IN_PROGRESS
            sheet.update_cell(idx, status_col, "IN_PROGRESS")
            return row

    return None
def get_lead_counts():
    """
    Return counts of leads grouped by status.
    Example: {"NEW": 5, "CALLED": 2}
    """
    rows = get_all_leads()
    counts = {}
    for row in rows:
        status = row.get("status", "UNKNOWN")
        counts[status] = counts.get(status, 0) + 1
    return counts
