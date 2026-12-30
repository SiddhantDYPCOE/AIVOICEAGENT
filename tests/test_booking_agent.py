from datetime import date
from app.agents import booking_agent as booking_module


def valid_state():
    return {
        "visit_id": "V105",
        "assigned_technician": "T103",
        "proposed_slot": "SLOT_4",
    }


def test_booking_agent_hands_off_when_required_information_is_missing():
    result = booking_module.booking_agent({"visit_id": "V105"})

    assert result["next_action"] == "HUMAN_HANDOFF"
    assert result["human_handoff"] is True
    assert "missing" in result["decision_reason"]


def test_booking_agent_hands_off_when_original_appointment_is_not_found(monkeypatch):
    monkeypatch.setattr(
        booking_module, "get_visit_appointment", lambda visit_id: None
    )

    result = booking_module.booking_agent(valid_state())

    assert result["next_action"] == "HUMAN_HANDOFF"
    assert result["human_handoff"] is True
    assert "could not be found" in result["decision_reason"]


def test_booking_agent_hands_off_when_reschedule_fails(monkeypatch):
    monkeypatch.setattr(
        booking_module,
        "get_visit_appointment",
        lambda visit_id: {
            "technician_id": "T101",
            "slot": "SLOT_1",
            "appointment_date": date.today(),
        },
    )
    monkeypatch.setattr(
        booking_module, "reschedule_appointment", lambda **kwargs: False
    )

    result = booking_module.booking_agent(valid_state())

    assert result["next_action"] == "HUMAN_HANDOFF"
    assert result["human_handoff"] is True
    assert "Booking failed" in result["decision_reason"]


def test_booking_agent_reschedules_and_assigns_waiting_customer(monkeypatch):
    calls = {}
    original = {
        "technician_id": "T101",
        "slot": "SLOT_1",
        "appointment_date": date.today(),
    }

    monkeypatch.setattr(
        booking_module, "get_visit_appointment", lambda visit_id: original
    )

    def fake_reschedule(**kwargs):
        calls["reschedule"] = kwargs
        return True

    def fake_waiting_assignment(**kwargs):
        calls["waiting"] = kwargs
        return {"customer_id": "C111"}

    monkeypatch.setattr(
        booking_module, "reschedule_appointment", fake_reschedule
    )
    monkeypatch.setattr(
        booking_module, "assign_waiting_customer_to_slot", fake_waiting_assignment
    )

    result = booking_module.booking_agent(valid_state())

    assert result["next_action"] == "RESCHEDULED"
    assert result["human_handoff"] is False
    assert calls["reschedule"]["visit_id"] == "V105"
    assert calls["reschedule"]["technician_id"] == "T103"
    assert calls["reschedule"]["slot"] == "SLOT_4"
    assert calls["waiting"]["technician_id"] == "T101"
    assert calls["waiting"]["slot"] == "SLOT_1"
    assert "C111" in result["decision_reason"]


def test_booking_agent_completes_when_no_waiting_customer_is_available(monkeypatch):
    monkeypatch.setattr(
        booking_module,
        "get_visit_appointment",
        lambda visit_id: {
            "technician_id": "T101",
            "slot": "SLOT_1",
            "appointment_date": date.today(),
        },
    )
    monkeypatch.setattr(
        booking_module, "reschedule_appointment", lambda **kwargs: True
    )
    monkeypatch.setattr(
        booking_module, "assign_waiting_customer_to_slot", lambda **kwargs: None
    )

    result = booking_module.booking_agent(valid_state())

    assert result["next_action"] == "RESCHEDULED"
    assert result["human_handoff"] is False
    assert "No eligible waiting-list customer" in result["decision_reason"]
