# phase_c_state.py
"""
Simple lead-state rules for the AI Call Bot.
Provides: can_transition, apply_transition, take_next_lead
"""

from typing import Optional, Tuple
import sheets_helper

VALID_STATUSES = {"NEW", "CALLED", "NO_ANSWER", "NOT_INTERESTED", "FOLLOW_UP"}

ALLOWED_TRANSITIONS = {
    "NEW": {"CALLED", "NOT_INTERESTED", "FOLLOW_UP"},
    "CALLED": {"FOLLOW_UP", "NO_ANSWER", "NOT_INTERESTED"},
    "NO_ANSWER": {"FOLLOW_UP", "CALLED", "NOT_INTERESTED"},
    "FOLLOW_UP": {"CALLED", "NOT_INTERESTED"},
    "NOT_INTERESTED": set()
}

def can_transition(current: Optional[str], new: str) -> bool:
    cur = (current or "").upper() or "NEW"
    newu = (new or "").upper()
    if cur == newu:
        return True
    if cur not in ALLOWED_TRANSITIONS:
        return False
    return newu in ALLOWED_TRANSITIONS[cur]

def apply_transition(lead_id: str, current_status: Optional[str], new_status: str, sheet_name: str = "Master", creds_path: Optional[str] = None) -> Tuple[bool, str]:
    """
    Validate using can_transition then call sheets_helper.update_lead_status.
    Returns (ok, message).
    """
    cur = (current_status or "").upper()
    newu = (new_status or "").upper()
    if not can_transition(cur, newu):
        return False, f"Invalid transition {cur} -> {newu}"
    ok, msg = sheets_helper.update_lead_status(str(lead_id), newu, sheet_name, creds_path)
    return ok, msg

def take_next_lead(sheet_name: str = "Master", creds_path: Optional[str] = None, agent: Optional[str] = None):
    """
    Find first NEW lead (optionally for an agent), mark it as CALLED and return the lead dict.
    Returns None if no suitable lead.
    """
    rows = sheets_helper.get_all_leads(sheet_name, creds_path)
    for r in rows:
        status = (r.get("status") or "").upper()
        lead_agent = (r.get("agent") or "")
        if status == "NEW" and (agent is None or str(lead_agent).strip().lower() == str(agent).strip().lower()):
            # attempt to claim it
            ok, msg = apply_transition(r.get("lead_id"), r.get("status"), "CALLED", sheet_name, creds_path)
            if ok:
                r["status"] = "CALLED"
                return r
    return None
