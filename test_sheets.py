from sheets_helper import add_lead, update_lead_status

# Step 1: Add a test lead
lead_id = add_lead("Ali Khan", "+923001234567", "Karachi", "Insurance")
print("✅ Added lead with ID:", lead_id)

# Step 2: Update that lead’s status
update_lead_status(lead_id, "CALLED", "Interested, follow-up tomorrow")
print("✅ Updated lead status successfully.")
