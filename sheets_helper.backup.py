import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime

# Authorize and return sheet object
def get_sheet(sheet_name="AI_Call_Bot_Master"):
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]
    # This points to the JSON key you moved into ai-call-bot/creds/
    creds = ServiceAccountCredentials.from_json_keyfile_name(
        "creds/service_account.json", scope
    )
    client = gspread.authorize(creds)
    sheet = client.open(sheet_name).sheet1
    return sheet

# Add a new lead to the sheet
def add_lead(name, phone, city, category):
    sheet = get_sheet()
    timestamp = datetime.now().isoformat()
    lead_id = f"lead_{int(datetime.now().timestamp())}"
    sheet.append_row([
        timestamp,
        lead_id,
        name,
        phone,
        city,
        category,
        "",          # agent
        "NEW",       # status
        "",          # notes
        "",          # last_call_at
        "0"          # attempts
    ])
    return lead_id

# Update an existing lead’s status
def update_lead_status(lead_id, status, notes=""):
    sheet = get_sheet()
    data = sheet.get_all_records()
    for i, row in enumerate(data, start=2):  # row 1 is header
        if row["lead_id"] == lead_id:
            sheet.update_cell(i, 8, status)  # status column (H)
            sheet.update_cell(i, 9, notes)   # notes column (I)
            sheet.update_cell(i, 10, datetime.now().isoformat())  # last_call_at (J)
            attempts = int(row["attempts"]) + 1
            sheet.update_cell(i, 11, str(attempts))  # attempts column (K)
            break
