
from datetime import date, timedelta

from app.graph.state import AgentState

from app.database.postgres_repository import (
    reschedule_appointment,
    get_visit_appointment,
    assign_waiting_customer_to_slot
)


def booking_agent(state: AgentState) -> dict:

    visit_id = state.get("visit_id")
    technician_id = state.get("assigned_technician")
    proposed_slot = state.get("proposed_slot")

    if not all([visit_id, technician_id, proposed_slot]):
        return {
            "next_action": "HUMAN_HANDOFF",
            "human_handoff": True,
            "decision_reason": "Required booking information is missing."
        }

    appointment_date = date.today() + timedelta(days=1)

    # 1. Retrieve the original appointment before rescheduling.
    original_appointment = get_visit_appointment(visit_id)

    if not original_appointment:
        return {
            "next_action": "HUMAN_HANDOFF",
            "human_handoff": True,
            "decision_reason": "Original appointment could not be found."
        }

    # 2. Update the customer's appointment.
    success = reschedule_appointment(
        visit_id=visit_id,
        technician_id=technician_id,
        appointment_date=appointment_date,
        slot=proposed_slot
    )

    if not success:
        return {
            "next_action": "HUMAN_HANDOFF",
            "human_handoff": True,
            "decision_reason": (
                "Booking failed because the proposed slot "
                "is unavailable or the appointment could not be updated."
            )
        }

    # 3. Identify the slot freed by rescheduling.
    old_technician_id = original_appointment["technician_id"]
    old_slot = original_appointment["slot"]
    old_date = original_appointment["appointment_date"]

    # 4. Assign a waiting-list customer to the freed slot.
    waiting_assignment = assign_waiting_customer_to_slot(
        technician_id=old_technician_id,
        appointment_date=old_date,
        slot=old_slot
    )

    # 5. Return the final workflow result.
    if waiting_assignment:
        waiting_message = (
            f" Waiting-list customer {waiting_assignment['customer_id']} "
            f"was assigned to the freed slot {old_slot}."
        )
    else:
        waiting_message = (
            f" No eligible waiting-list customer was available "
            f"for the freed slot {old_slot}."
        )

    return {
        "next_action": "RESCHEDULED",
        "human_handoff": False,
        "decision_reason": (
            f"Customer accepted the alternative slot. "
            f"Appointment updated to {proposed_slot} "
            f"with technician {technician_id}."
            f"{waiting_message}"
        )
    }
