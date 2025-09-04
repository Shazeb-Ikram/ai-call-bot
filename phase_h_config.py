from pathlib import Path

# Local CSV logging (per-day file under logs/)
LOGS_DIR = Path("logs")

# Google Sheets
SPREADSHEET_TITLE = "AI Call Bot Master"   # <- the spreadsheet that contains your "Master" sheet
MASTER_SHEET_NAME = "Master"               # Phase B sheet with your lead state columns
EVENTS_SHEET_NAME = "Events"               # New: detailed event log
SUMMARY_SHEET_NAME = "Summary"             # New: daily summary

# Service account JSON path (Phase B)
SERVICE_ACCOUNT_FILE = "service_account.json"

# Timezone for timestamps/daily rollups
TIMEZONE = "Asia/Karachi"
