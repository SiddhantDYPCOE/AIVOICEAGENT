from datetime import date

import pytest

from app.agents import scheduling_agent as scheduling_module


def test_identify_slot_supports_slot_names_and_time_aliases():
    assert scheduling_module.identify_slot("Slot 1") == "SLOT_1"
    assert scheduling_module.identify_slot("10 AM") == "SLOT_1"
    assert scheduling_module.identify_slot("12 PM") == "SLOT_2"
    assert scheduling_module.identify_slot("2 PM") == "SLOT_3"
    assert scheduling_module.identify_slot("4 PM") == "SLOT_4"
    assert scheduling_module.identify_slot("some time later") is None


def test_scheduling_agent_hands_off_when_time_is_missing():
    result = scheduling_module.scheduling_agent({"preferred_time": None})

    assert result["next_action"] == "HUMAN_HANDOFF"
    assert result["human_handoff"] is True
    assert "missing" in result["decision_reason"]


def test_scheduling_agent_hands_off_when_time_cannot_be_mapped():
    result = scheduling_module.scheduling_agent({
        "preferred_time": "sometime after lunch, maybe"
    })

    assert result["next_action"] == "HUMAN_HANDOFF"
    assert result["human_handoff"] is True


def test_scheduling_agent_returns_requested_available_slot(monkeypatch):
    monkeypatch.setattr(
        scheduling_module,
        "find_technician_for_requested_slot",
        lambda appointment_date, requested_slot: {
            "technician_id": "T101",
            "technician_name": "Technician One",
            "slot": requested_slot,
        },
    )

    result = scheduling_module.scheduling_agent({"preferred_time": "10 AM"})

    assert result["requested_slot"] == "SLOT_1"
    assert result["proposed_slot"] == "SLOT_1"
    assert result["assigned_technician"] == "T101"
    assert result["next_action"] == "SLOT_AVAILABLE"
    assert result["human_handoff"] is False


def test_scheduling_agent_offers_alternative_when_requested_slot_is_full(monkeypatch):
    monkeypatch.setattr(
        scheduling_module,
        "find_technician_for_requested_slot",
        lambda appointment_date, requested_slot: None,
    )
    monkeypatch.setattr(
        scheduling_module,
        "find_available_slot",
        lambda appointment_date: {
            "technician_id": "T102",
            "technician_name": "Technician Two",
            "slot": "SLOT_4",
        },
    )

    result = scheduling_module.scheduling_agent({"preferred_time": "10 AM"})

    assert result["requested_slot"] == "SLOT_1"
    assert result["proposed_slot"] == "SLOT_4"
    assert result["assigned_technician"] == "T102"
    assert result["next_action"] == "OFFER_ALTERNATIVE"
    assert result["human_handoff"] is False


def test_scheduling_agent_hands_off_when_all_slots_are_full(monkeypatch):
    monkeypatch.setattr(
        scheduling_module,
        "find_technician_for_requested_slot",
        lambda appointment_date, requested_slot: None,
    )
    monkeypatch.setattr(
        scheduling_module,
        "find_available_slot",
        lambda appointment_date: None,
    )

    result = scheduling_module.scheduling_agent({"preferred_time": "10 AM"})

    assert result["next_action"] == "HUMAN_HANDOFF"
    assert result["human_handoff"] is True
