import pytest

from app.agents.decision_agent import decision_agent


@pytest.mark.parametrize(
    ("state", "expected_action", "expected_handoff"),
    [
        ({"intent": "DO_NOT_CALL"}, "DO_NOT_CONTACT", False),
        ({"do_not_call": True}, "DO_NOT_CONTACT", False),
        ({"urgent": True}, "HUMAN_HANDOFF", True),
        ({"unclear_details": True}, "HUMAN_HANDOFF", True),
        ({"next_action": "SLOT_AVAILABLE", "proposed_slot": "SLOT_2", "assigned_technician": "T101"}, "RESCHEDULE_PENDING_CONFIRMATION", False),
        ({"next_action": "OFFER_ALTERNATIVE", "decision_reason": "Alternative available"}, "OFFER_ALTERNATIVE", False),
        ({"next_action": "HUMAN_HANDOFF", "decision_reason": "No suitable slot was found."}, "HUMAN_HANDOFF", True),
        ({"intent": "CANCEL"}, "CANCEL", False),
        ({"intent": "CONFIRM", "appliance_problem": "Fridge not cooling"}, "SCHEDULE", False),
        ({"intent": "CONFIRM"}, "HUMAN_HANDOFF", True),
        ({"intent": "RESCHEDULE"}, "RESCHEDULE", False),
        ({"intent": "NO_RESPONSE"}, "FOLLOW_UP", False),
        ({"intent": "INVALID_INPUT"}, "FOLLOW_UP", False),
    ],
)
def test_decision_agent_routes_state(state, expected_action, expected_handoff):
    result = decision_agent(state)

    assert result["next_action"] == expected_action
    assert result["human_handoff"] is expected_handoff
    assert result["decision_reason"]


def test_do_not_call_takes_priority_over_urgent_flag():
    result = decision_agent({
        "intent": "DO_NOT_CALL",
        "urgent": True,
    })

    assert result["next_action"] == "DO_NOT_CONTACT"
    assert result["human_handoff"] is False
