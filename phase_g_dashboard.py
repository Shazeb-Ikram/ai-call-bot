#!/usr/bin/env python3
"""
Phase G Dashboard — with status update buttons
"""

import gradio as gr
from sheets_helper import get_lead_counts
from lead_state import take_next_lead, update_lead_status, STATUS_NO_ANSWER, STATUS_NOT_INTERESTED, STATUS_FOLLOW_UP, STATUS_CALLED

current_lead = None

def refresh_counts():
    return str(get_lead_counts())

def take_lead():
    global current_lead
    lead = take_next_lead()
    if not lead:
        return "❌ No new leads available."
    current_lead = lead
    return f"📞 Lead taken: {lead}"

def mark_status(new_status):
    global current_lead
    if not current_lead:
        return "⚠️ No active lead."
    update_lead_status(current_lead["lead_id"], new_status)
    return f"✅ Lead {current_lead['lead_id']} marked as {new_status}"

with gr.Blocks() as demo:
    gr.Markdown("## 📊 AI Call Bot Dashboard")

    with gr.Row():
        refresh_btn = gr.Button("🔄 Refresh Counts")
        counts_out = gr.Textbox(label="Lead Counts")

    with gr.Row():
        take_btn = gr.Button("📞 Take Next Lead")
        lead_out = gr.Textbox(label="Current Lead")

    with gr.Row():
        btn_called = gr.Button("✅ Mark Called")
        btn_no_answer = gr.Button("📵 Mark No Answer")
        btn_not_interested = gr.Button("🙅 Not Interested")
        btn_follow_up = gr.Button("⏰ Follow Up")
        status_out = gr.Textbox(label="Status Update")

    refresh_btn.click(fn=refresh_counts, outputs=counts_out)
    take_btn.click(fn=take_lead, outputs=lead_out)

    btn_called.click(fn=lambda: mark_status(STATUS_CALLED), outputs=status_out)
    btn_no_answer.click(fn=lambda: mark_status(STATUS_NO_ANSWER), outputs=status_out)
    btn_not_interested.click(fn=lambda: mark_status(STATUS_NOT_INTERESTED), outputs=status_out)
    btn_follow_up.click(fn=lambda: mark_status(STATUS_FOLLOW_UP), outputs=status_out)

if __name__ == "__main__":
    demo.launch()
