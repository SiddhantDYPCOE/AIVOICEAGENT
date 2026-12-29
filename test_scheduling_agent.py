
from app.agents.scheduling_agent import scheduling_agent


test_cases = [
    {
        "customer_id": "C101",
        "visit_id": "V101",
        "preferred_time": "9 AM"
    },
    {
        "customer_id": "C102",
        "visit_id": "V102",
        "preferred_time": "3 PM"
    },
    {
        "customer_id": "C103",
        "visit_id": "V103",
        "preferred_time": "sometime later"
    }
]


for test in test_cases:
    print("\nCustomer:", test["customer_id"])

    result = scheduling_agent(test)

    print("Requested slot:", result.get("requested_slot"))
    print("Proposed slot:", result.get("proposed_slot"))
    print("Next action:", result.get("next_action"))
    print("Reason:", result.get("decision_reason"))
