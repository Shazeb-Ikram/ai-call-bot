import gspread
import os

CREDS_PATH = os.path.join(os.path.dirname(__file__), "creds", "service_account.json")

print("Using creds:", CREDS_PATH)

gc = gspread.service_account(filename=CREDS_PATH)

# List all spreadsheets this account can access
print("Spreadsheets available to service account:")
for sh in gc.openall():
    print("-", sh.title)
