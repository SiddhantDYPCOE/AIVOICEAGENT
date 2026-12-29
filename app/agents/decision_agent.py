
from app.graph.state import AgentState


def decision_agent(state: AgentState) -> dict:
    intent = state.get("intent")
    urgent = state.get("urgent", False)
    unclear_details = state.get("unclear_details", False)

    scheduling_action = state.get("next_action")

    # 1. Customer requested no further calls
    if state.get("do_not_call", False) or intent == "DO_NOT_CALL":
        return {
            "next_action": "DO_NOT_CONTACT",
            "human_handoff": False,
            "do_not_call": True,
            "decision_reason": "Customer requested no further calls."
        }

    # 2. Urgent repair issue
    if urgent:
        return {
            "next_action": "HUMAN_HANDOFF",
            "human_handoff": True,
            "decision_reason": "Potentially dangerous appliance issue detected."
        }

    # 3. Unclear repair details
    if unclear_details:
        return {
            "next_action": "HUMAN_HANDOFF",
            "human_handoff": True,
            "decision_reason": "Customer provided ambiguous repair details."
        }

    # 4. Process Scheduling Agent results
    if scheduling_action == "SLOT_AVAILABLE":
        return {
            "next_action": "RESCHEDULE_PENDING_CONFIRMATION",
            "human_handoff": False,
            "decision_reason": (
                f"Requested slot {state.get('proposed_slot')} is available "
                f"with technician {state.get('assigned_technician')}. "
                "Waiting for customer confirmation."
            )
        }

    if scheduling_action == "OFFER_ALTERNATIVE":
        return {
            "next_action": "OFFER_ALTERNATIVE",
            "human_handoff": False,
            "decision_reason": state.get("decision_reason")
        }

    if scheduling_action == "HUMAN_HANDOFF":
        return {
            "next_action": "HUMAN_HANDOFF",
            "human_handoff": True,
            "decision_reason": state.get("decision_reason")
        }

    # 5. Cancellation
    if intent == "CANCEL":
        return {
            "next_action": "CANCEL",
            "human_handoff": False,
            "decision_reason": "Customer requested appointment cancellation."
        }

    # 6. Confirmation
    if intent == "CONFIRM":
        if not state.get("appliance_problem"):
            return {
                "next_action": "HUMAN_HANDOFF",
                "human_handoff": True,
                "decision_reason": "Appliance problem details are missing."
            }

        return {
            "next_action": "SCHEDULE",
            "human_handoff": False,
            "decision_reason": (
                "Customer confirmed the appointment and provided repair details."
            )
        }

    # 7. Rescheduling without a specific time
    if intent == "RESCHEDULE":
        return {
            "next_action": "RESCHEDULE",
            "human_handoff": False,
            "decision_reason": (
                "Customer requested a different appointment time."
            )
        }

    # 8. No response
    if intent == "NO_RESPONSE":
        return {
            "next_action": "FOLLOW_UP",
            "human_handoff": False,
            "decision_reason": (
                "Customer did not answer. Another contact attempt is required."
            )
        }

    # 9. Invalid or unsupported response
    return {
        "next_action": "FOLLOW_UP",
        "human_handoff": False,
        "decision_reason": (
            "Customer response was invalid or unsupported."
        )
    }
