
import re
from datetime import date, timedelta

from app.graph.state import AgentState
from app.database.postgres_repository import (
    find_technician_for_requested_slot,
    find_available_slot
)


SLOT_WINDOWS = {
    "SLOT_1": ["9-11", "9 am", "10 am", "morning"],
    "SLOT_2": ["11-1", "11 am", "12 pm"],
    "SLOT_3": ["1-3", "1 pm", "2 pm", "afternoon"],
    "SLOT_4": ["3-5", "3 pm", "4 pm", "evening"]
}


def identify_slot(preferred_time: str) -> str | None:

    value = preferred_time.lower().strip()

    match = re.search(r"slot[\s_-]*([1-4])", value)

    if match:
        return f"SLOT_{match.group(1)}"

    for slot, aliases in SLOT_WINDOWS.items():
        for alias in aliases:
            if alias in value:
                return slot

    return None


def scheduling_agent(state: AgentState) -> dict:

    preferred_time = state.get("preferred_time")

    if not preferred_time:
        return {
            "next_action": "HUMAN_HANDOFF",
            "human_handoff": True,
            "decision_reason": "Customer's preferred appointment time is missing."
        }

    requested_slot = identify_slot(preferred_time)

    if not requested_slot:
        return {
            "next_action": "HUMAN_HANDOFF",
            "human_handoff": True,
            "decision_reason": (
                f"Could not map requested time '{preferred_time}' "
                "to a standardized appointment slot."
            )
        }

    appointment_date = date.today() + timedelta(days=1)

    technician = find_technician_for_requested_slot(
        appointment_date,
        requested_slot
    )

    if technician:
        return {
            "requested_slot": requested_slot,
            "assigned_technician": technician["technician_id"],
            "proposed_slot": requested_slot,
            "next_action": "SLOT_AVAILABLE",
            "human_handoff": False,
            "decision_reason": (
                f"{requested_slot} is available with "
                f"{technician['technician_name']}."
            )
        }

    
    alternative = find_available_slot(appointment_date)

    if alternative:
        return {
            "requested_slot": requested_slot,
            "assigned_technician": alternative["technician_id"],
            "proposed_slot": alternative["slot"],
            "next_action": "OFFER_ALTERNATIVE",
            "human_handoff": False,
            "decision_reason": (
                f"{requested_slot} is fully booked. "
                f"Offering {alternative['slot']} with "
                f"{alternative['technician_name']} instead."
            )
        }

    return {
        "requested_slot": requested_slot,
        "next_action": "HUMAN_HANDOFF",
        "human_handoff": True,
        "decision_reason": (
            "Requested slot and all alternative slots are fully booked."
        )
    }
