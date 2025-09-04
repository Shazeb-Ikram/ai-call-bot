# lead_state.py
import datetime
from sheets_helper import get_sheet, COLS

# ---- Status Enum ----
STATUS_NEW = "NEW"
STATUS_CALLED = "CALLED"
STATUS_NO_ANSWER = "NO_ANSWER"
STATUS_NOT_INTERESTED = "NOT_INTERESTED"
STATUS_FOLLOW_UP = "FOLLOW_UP"

# Dictionary version (for Phase G UI and elsewhere)
STATUS_ENUM = {
    "NEW": STATUS_NEW,
    "CALLED": STATUS_CALLED,
    "NO_ANSWER": STATUS_NO_ANSWER,
    "NOT_INTERESTED": STATUS_NOT_INTERESTED,
    "FOLLOW_UP": STATUS_FOLLOW_UP,
}

# Only agent for now (round-robin stub kept simple)
DEFAULT_AGENT = "Sirjeel"

def _now_iso():
    return datetime.datetime.now().isoformat(timespec="seconds")

def _safe_int(x):
    try:
        return int(x)
    except Exception:
        return 0

def take_next_lead(agent_name=DEFAULT_AGENT):
    """
    Picks the first NEW lead, assigns it if unassigned, marks CALLED, increments attempts.
    """
    ws = get_sheet()
    records = ws.get_all_records()
    for row_idx, rec in enumerate(records, start=2):
        status = (rec.get("status") or "").strip().upper()
        agent = (rec.get("agent") or "").strip()

        if status != STATUS_NEW:
            continue

        if not agent:
            ws.update_cell(row_idx, COLS["agent"], agent_name)
            agent = agent_name

        if agent != agent_name:
            continue

        attempts = _safe_int(rec.get("attempts"))
        now = _now_iso()

        ws.update_cell(row_idx, COLS["status"], STATUS_CALLED)
        ws.update_cell(row_idx, COLS["notes"], "")
        ws.update_cell(row_idx, COLS["last_call_at"], now)
        ws.update_cell(row_idx, COLS["attempts"], attempts + 1)

        out = dict(rec)
        out.update({
            "agent": agent,
            "status": STATUS_CALLED,
            "notes": "",
            "last_call_at": now,
            "attempts": attempts + 1,
            "_row": row_idx,
        })
        return out

    return None

def update_lead_status(lead_id, new_status, notes=""):
    ws = get_sheet()
    records = ws.get_all_records()
    for row_idx, rec in enumerate(records, start=2):
        if str(rec.get("lead_id")) == str(lead_id):
            now = _now_iso()
            ws.update_cell(row_idx, COLS["status"], new_status)
            ws.update_cell(row_idx, COLS["notes"], notes)
            ws.update_cell(row_idx, COLS["last_call_at"], now)
            return True
    return False

def release_lead(lead_id):
    ws = get_sheet()
    records = ws.get_all_records()
    for row_idx, rec in enumerate(records, start=2):
        if str(rec.get("lead_id")) == str(lead_id):
            ws.update_cell(row_idx, COLS["agent"], "")
            ws.update_cell(row_idx, COLS["status"], STATUS_NEW)
            ws.update_cell(row_idx, COLS["notes"], "")
            return True
    return False

def count_by_status():
    ws = get_sheet()
    records = ws.get_all_records()
    counts = {}
    for rec in records:
        s = (rec.get("status") or "").strip().upper()
        counts[s] = counts.get(s, 0) + 1
    return counts
