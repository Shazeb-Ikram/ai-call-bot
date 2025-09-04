# phase_g_ui.py
import gradio as gr
from sheets_helper import get_all_leads
from lead_state import take_next_lead, update_lead_status, STATUS_ENUM

active_lead = None
TRANSCRIPT_FILE = "transcript.txt"

def refresh_queue(agent_filter=""):
    leads = get_all_leads()
    if agent_filter:
        leads = [l for l in leads if (l.get("agent") or "").lower() == agent_filter.lower()]
    rows = [
        [l.get("lead_id"), l.get("name"), l.get("phone"), l.get("city"), l.get("status")]
        for l in leads
    ]
    return rows

def take_lead(agent="Sirjeel"):
    global active_lead
    active_lead = take_next_lead(agent)
    return active_lead

def set_status(status, notes=""):
    global active_lead
    if not active_lead:
        return "No active lead", gr.update()
    update_lead_status(active_lead["lead_id"], status, notes)
    msg = f"Lead {active_lead['lead_id']} marked as {status} with notes: {notes}"
    active_lead = None
    return msg, gr.update(value="")  # clear notes box

def load_transcript():
    try:
        with open(TRANSCRIPT_FILE, "r") as f:
            return f.read()
    except FileNotFoundError:
        return "No transcript available yet."

with gr.Blocks() as demo:
    with gr.Row():
        
        with gr.Column():
            agent_filter = gr.Textbox(label="Filter by Agent", value="Sirjeel")
            queue = gr.Dataframe(headers=["Lead ID", "Name", "Phone", "City", "Status"], interactive=False)
            refresh_btn = gr.Button("Refresh Queue")
        
       
        with gr.Column():
            take_btn = gr.Button("Take Next Lead")
            lead_info = gr.JSON(label="Active Lead")
            notes_box = gr.Textbox(label="Notes", placeholder="Type call notes here...")
            follow_btn = gr.Button("Follow Up")
            notint_btn = gr.Button("Not Interested")
            noans_btn = gr.Button("No Answer")
            status_msg = gr.Textbox(label="Status Message")

       
        with gr.Column():
            transcript = gr.Textbox(label="Transcript", lines=15, interactive=False)
            load_transcript_btn = gr.Button("Load Transcript")

   
    refresh_btn.click(fn=refresh_queue, inputs=[agent_filter], outputs=[queue])
    take_btn.click(fn=take_lead, inputs=[agent_filter], outputs=[lead_info])
    follow_btn.click(lambda notes: set_status(STATUS_ENUM["FOLLOW_UP"], notes), inputs=[notes_box], outputs=[status_msg, notes_box])
    notint_btn.click(lambda notes: set_status(STATUS_ENUM["NOT_INTERESTED"], notes), inputs=[notes_box], outputs=[status_msg, notes_box])
    noans_btn.click(lambda notes: set_status(STATUS_ENUM["NO_ANSWER"], notes), inputs=[notes_box], outputs=[status_msg, notes_box])
    load_transcript_btn.click(fn=load_transcript, inputs=[], outputs=[transcript])

demo.launch()
