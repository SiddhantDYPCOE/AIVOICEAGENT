
from app.graph.workflow import graph

initial_state = {
    "customer_id": "C104",
    "visit_id": "V104",
    "customer_input": "",
    "detail_input": "Come 3 pm",
    "agent_response": None,
    "call_status": None,
    "customer_choice": None,
    "intent": None,
    "appliance_problem": None,
    "landmark": None,
    "preferred_time": None,
    "language": None,
    "urgent": False,
    "unclear_details": False,
    "do_not_call": False,
    "transcript": [],
    "next_action": None,
    "decision_reason": None,
    "human_handoff": False
}
config = {
    "configurable": {
        "thread_id": "reschedule-test-002"
    }
}
result = graph.invoke(initial_state, config=config)

print("\nFinal workflow state:")
print(result)
