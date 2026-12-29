
from langgraph.types import interrupt

from app.graph.state import AgentState


def reschedule_confirmation_agent(state: AgentState) -> dict:

    # Pause the workflow and wait for the customer's response.
    customer_input = interrupt({
        "message": (
            f"We can offer you {state.get('proposed_slot')} "
            f"with technician {state.get('assigned_technician')}. "
            "Would you like to accept this slot?"
        ),
        "expected_response": "ACCEPT or REJECT"
    })

    customer_input = str(customer_input).strip().lower()

    accept_responses = {
        "yes", "yeah", "yep", "ok", "okay",
        "accept", "accept it", "book it",
        "haan", "ha", "han", "theek hai",
        "manzoor", "kar do"
    }

    reject_responses = {
        "no", "nope", "reject", "reject it",
        "not interested", "nahi", "nahin",
        "mat karo", "rehne do"
    }

    if customer_input in accept_responses:
        confirmation = "ACCEPT"

    elif customer_input in reject_responses:
        confirmation = "REJECT"

    else:
        confirmation = "UNCLEAR"

    return {
        "reschedule_confirmation": confirmation,
        "transcript": [
            {
                "speaker": "CUSTOMER",
                "message": customer_input
            },
            {
                "speaker": "AGENT",
                "message": (
                    f"Rescheduling confirmation result: {confirmation}"
                )
            }
        ]
    }
