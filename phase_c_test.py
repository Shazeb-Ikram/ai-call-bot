# phase_c_test.py
from lead_state import (
    take_next_lead,
    update_lead_status,
    release_lead,
    count_by_status,
    STATUS_FOLLOW_UP,
    DEFAULT_AGENT,
)

print("Counts before:", count_by_status())

lead = take_next_lead(DEFAULT_AGENT)
if not lead:
    print("No NEW leads found.")
else:
    print("Took lead:", {k: lead.get(k) for k in ("lead_id","name","phone","status","attempts")})
    ok = update_lead_status(lead["lead_id"], STATUS_FOLLOW_UP, "Call back tomorrow 11:00")
    print("Follow-up set:", ok)

print("Counts after:", count_by_status())
