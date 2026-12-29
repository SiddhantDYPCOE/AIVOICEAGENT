
from app.graph.workflow import graph


initial_state = {
    "customer_id": "C105",
    "visit_id": "V105",

    "customer_input": "3",
    "detail_input": "Come at 3 PM.",

    # Simulated response after the slot is offered
    "reschedule_confirmation_input": "Yes",

    "transcript": [],
    "do_not_call": False,
    "urgent": False,
    "unclear_details": False,
    "human_handoff": False
}


result = graph.invoke(initial_state)

print("\nFINAL WORKFLOW RESULT")

print("Intent:", result.get("intent"))
print("Confirmation:", result.get("reschedule_confirmation"))
print("Assigned technician:", result.get("assigned_technician"))
print("Proposed slot:", result.get("proposed_slot"))
print("Next action:", result.get("next_action"))
print("Human handoff:", result.get("human_handoff"))
print("Reason:", result.get("decision_reason"))
