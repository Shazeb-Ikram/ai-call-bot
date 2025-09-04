from phase_h_logger import log_event
from phase_h_summary import make_summary_for, append_summary_to_sheet

# Simulate events for one lead
log_event(lead_id="L-1001", agent="Sirjeel", event="CALL_STARTED", status="CALLED", notes="Initial call started")
log_event(lead_id="L-1001", agent="Sirjeel", event="STATUS_UPDATE", status="FOLLOW_UP", notes="Asked to call tmrw", meta={"call_back_at":"2025-09-04 11:00"})
log_event(lead_id="L-1002", agent="Sirjeel", event="NO_ANSWER", status="NO_ANSWER", notes="3 rings, no pickup")

# Make + append daily summary (for today)
summary = make_summary_for()
print("SUMMARY PREVIEW:", summary)
append_summary_to_sheet(summary)
print("Done.")
