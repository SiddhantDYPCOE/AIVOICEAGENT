from app.agents.calling_agent import calling_agent


test_inputs = ["1", "2", "3", "7", ""]

for customer_input in test_inputs:
    state = {
        "customer_input": customer_input
    }

    result = calling_agent(state)

    print("\nInput:", repr(customer_input))
    print("Intent:", result["intent"])
    print("Response:", result["agent_response"])