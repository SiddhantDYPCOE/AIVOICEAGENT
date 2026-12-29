
from app.graph.state import AgentState


def calling_agent(state: AgentState) -> dict:


    customer_input = state.get("customer_input")

    # Case 1: Customer did not answer
    if customer_input is None or customer_input.strip() == "":
        return {
            "call_status": "NO_ANSWER",
            "customer_choice": None,
            "intent": "NO_RESPONSE",
            "agent_response": "The customer did not answer the call.",
            "human_handoff": False,
            "transcript": [
                {
                    "speaker": "AGENT",
                    "message": "Please press 1 to confirm, 2 to cancel, or 3 to reschedule."
                },
                {
                    "speaker": "CUSTOMER",
                    "message": "No response"
                }
            ]
        }

    normalized_input = customer_input.strip().lower()

    opt_out_phrases = [
        "do not call",
        "don't call",
        "do not call me again",
        "don't call me again",
        "stop calling me",
        "stop calling",
        "do not contact me",
        "don't contact me",
        "stop contacting me"
    ]

    if any(phrase in normalized_input for phrase in opt_out_phrases):
        return {
            "call_status": "ANSWERED",
            "customer_choice": None,
            "intent": "DO_NOT_CALL",
            "do_not_call": True,
            "agent_response": "Your request has been recorded. We will not call you again.",
            "human_handoff": False,
            "transcript": [
                {
                    "speaker": "AGENT",
                    "message": "Please press 1 to confirm, 2 to cancel, or 3 to reschedule."
                },
                {
                    "speaker": "CUSTOMER",
                    "message": customer_input
                },
                {
                    "speaker": "AGENT",
                    "message": "Your request has been recorded. We will not call you again."
                }
            ]
        }

    choice = customer_input.strip()

    if choice == "1":
        response = "Thank you! Your repair visit is confirmed for tomorrow."
        intent = "CONFIRM"

    elif choice == "2":
        response = "Your repair visit cancellation request has been recorded."
        intent = "CANCEL"

    elif choice == "3":
        response = "Sure! We will help you reschedule your repair visit."
        intent = "RESCHEDULE"

    else:
        response = "Invalid choice. Please press 1 to confirm, 2 to cancel, or 3 to reschedule."
        intent = "INVALID_INPUT"

    return {
        "call_status": "ANSWERED",
        "customer_choice": choice,
        "intent": intent,
        "agent_response": response,
        "human_handoff": False,
        "transcript": [
            {
                "speaker": "AGENT",
                "message": "Please press 1 to confirm, 2 to cancel, or 3 to reschedule."
            },
            {
                "speaker": "CUSTOMER",
                "message": choice
            },
            {
                "speaker": "AGENT",
                "message": response
            }
        ]
    }
