
from datetime import date

from app.graph.workflow import graph


config = {
    "configurable": {
        "thread_id": "waiting-reschedule-test-001"
    }
}


initial_state = {
    "customer_id": "C105",
    "visit_id": "V105",

    "customer_input": "3",
    "detail_input": (
        "My washing machine is leaking water. "
        "Please come at 3 PM."
    ),

    "transcript": [],

    "human_handoff": False,
    "urgent": False,
    "unclear_details": False,
    "do_not_call": False
}


print("\nStarting rescheduling workflow...\n")

# Start workflow until it pauses for customer confirmation.
result = graph.invoke(initial_state, config=config)

if "__interrupt__" in result:

    print("WORKFLOW PAUSED")
    print("Proposed slot:", result.get("proposed_slot"))
    print("Assigned technician:", result.get("assigned_technician"))

    response = input("\nCustomer response (Yes/No): ")

    from langgraph.types import Command

    result = graph.invoke(
        Command(resume=response),
        config=config
    )


print("\n========== FINAL WORKFLOW RESULT ==========")

print("Intent:", result.get("intent"))
print("Confirmation:", result.get("reschedule_confirmation"))
print("Next action:", result.get("next_action"))
print("Human handoff:", result.get("human_handoff"))
print("Reason:", result.get("decision_reason"))


print("\n========== TOMORROW'S SCHEDULE ==========")

from app.database.postgres_repository import get_tomorrow_schedule

tomorrow = date.today().replace(day=date.today().day) 
from datetime import timedelta
tomorrow = date.today() + timedelta(days=1)

schedule = get_tomorrow_schedule(tomorrow)

for appointment in schedule:
    print(appointment)


print("\n========== WAITING LIST ==========")

from app.database.postgres_repository import get_waiting_list

for customer in get_waiting_list():
    print(customer)
