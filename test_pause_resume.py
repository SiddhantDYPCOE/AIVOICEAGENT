
from langgraph.types import Command

from app.graph.workflow import graph


# Unique ID for this conversation
config = {
    "configurable": {
        "thread_id": "reschedule-test-001"
    }
}


# Initial workflow input
initial_state = {
    "customer_id": "C105",
    "visit_id": "V105",

    "customer_input": "3",
    "detail_input": "My refrigerator is not cooling. Come at 3 PM.",

    "reschedule_confirmation_input": None,

    "transcript": [],

    "human_handoff": False,
    "urgent": False,
    "unclear_details": False,
    "do_not_call": False
}


print("\nStarting workflow...\n")

# Start workflow
result = graph.invoke(initial_state, config=config)


# Check whether the workflow paused
if "__interrupt__" in result:

    print("\nWORKFLOW PAUSED")
    print("Interrupt information:", result["__interrupt__"])

    customer_response = input(
        "\nCustomer response (Yes/No): "
    )

    # Resume the same workflow
    result = graph.invoke(
        Command(resume=customer_response),
        config=config
    )


print("\nFINAL WORKFLOW RESULT")

print("Intent:", result.get("intent"))
print("Confirmation:", result.get("reschedule_confirmation"))
print("Assigned technician:", result.get("assigned_technician"))
print("Proposed slot:", result.get("proposed_slot"))
print("Next action:", result.get("next_action"))
print("Human handoff:", result.get("human_handoff"))
print("Reason:", result.get("decision_reason"))
