from app.agents.decision_agent import decision_agent


state = {
    "intent": "CONFIRM",
    "appliance_problem": "Washing machine making noise",
    "urgent": False,
    "unclear_details": False,
    "do_not_call": False
}

result = decision_agent(state)

print(result)