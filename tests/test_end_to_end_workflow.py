from datetime import date

from langgraph.types import Command

from app.agents import detail_agent as detail_module
from app.agents import scheduling_agent as scheduling_module
from app.agents import booking_agent as booking_module
from app.agents import persistence_agent as persistence_module
from app.graph.workflow import graph


class FakeStructuredLLM:
    def __init__(self, response):
        self.response = response

    def with_structured_output(self, schema):
        return self

    def invoke(self, prompt):
        return self.response


class FakeRepairDetails:
    appliance_problem = "Refrigerator is not cooling"
    landmark = "Near City Mall"
    preferred_time = "10 AM"
    language = "English"
    urgent = False
    unclear_details = False


def test_complete_reschedule_workflow_pauses_books_and_persists(monkeypatch):
    persistence_calls = []

    # Mock only the external LLM call. The real detail agent still runs.
    monkeypatch.setattr(
        detail_module,
        "get_llm",
        lambda: FakeStructuredLLM(FakeRepairDetails()),
    )

    # Mock database lookups used by the real scheduling agent.
    monkeypatch.setattr(
        scheduling_module,
        "find_technician_for_requested_slot",
        lambda appointment_date, requested_slot: {
            "technician_id": "T103",
            "technician_name": "Technician Three",
            "slot": requested_slot,
        },
    )

    # Mock database operations used by the real booking agent.
    monkeypatch.setattr(
        booking_module,
        "get_visit_appointment",
        lambda visit_id: {
            "technician_id": "T101",
            "slot": "SLOT_2",
            "appointment_date": date.today(),
        },
    )
    monkeypatch.setattr(
        booking_module,
        "reschedule_appointment",
        lambda **kwargs: True,
    )
    monkeypatch.setattr(
        booking_module,
        "assign_waiting_customer_to_slot",
        lambda **kwargs: {"customer_id": "C111"},
    )

    # Capture persistence calls instead of writing to real MongoDB.
    monkeypatch.setattr(
        persistence_module,
        "save_call_transcript",
        lambda state: persistence_calls.append(
            ("transcript", state.copy())
        ) or "transcript-test-id",
    )
    monkeypatch.setattr(
        persistence_module,
        "save_extracted_details",
        lambda state: persistence_calls.append(
            ("details", state.copy())
        ) or "details-test-id",
    )
    monkeypatch.setattr(
        persistence_module,
        "save_agent_decision",
        lambda state: persistence_calls.append(
            ("decision", state.copy())
        ) or "decision-test-id",
    )

    config = {
        "configurable": {
            "thread_id": "pytest-complete-reschedule-workflow"
        }
    }

    initial_state = {
        "customer_id": "C105",
        "visit_id": "V105",
        "customer_input": "3",
        "detail_input": (
            "My refrigerator is not cooling. "
            "I live near City Mall and prefer 10 AM."
        ),
        "transcript": [],
        "do_not_call": False,
        "urgent": False,
        "unclear_details": False,
        "human_handoff": False,
    }

    # Run the actual compiled LangGraph. It should pause for confirmation.
    paused = graph.invoke(initial_state, config=config)

    assert paused.get("__interrupt__")
    assert paused["intent"] == "RESCHEDULE"
    assert paused["proposed_slot"] == "SLOT_1"
    assert paused["assigned_technician"] == "T103"

    # Resume the same graph after the customer accepts the proposed slot.
    completed = graph.invoke(
        Command(resume="yes"),
        config=config,
    )

    assert completed["reschedule_confirmation"] == "ACCEPT"
    assert completed["next_action"] == "RESCHEDULED"
    assert completed["human_handoff"] is False
    assert completed["appliance_problem"] == "Refrigerator is not cooling"
    assert completed["proposed_slot"] == "SLOT_1"

    # Verify that all three persistence operations were reached.
    assert [call[0] for call in persistence_calls] == [
        "transcript",
        "details",
        "decision",
    ]

    persisted_state = persistence_calls[-1][1]
    assert persisted_state["next_action"] == "RESCHEDULED"
    assert persisted_state["reschedule_confirmation"] == "ACCEPT"
    assert any(
        entry["message"] == "yes"
        for entry in persisted_state["transcript"]
    )


def prepare_reschedule_workflow(monkeypatch, *, slots_available=True):
    """Configure shared external dependencies for reschedule path tests."""
    persistence_calls = []
    booking_calls = []

    monkeypatch.setattr(
        detail_module,
        "get_llm",
        lambda: FakeStructuredLLM(FakeRepairDetails()),
    )

    monkeypatch.setattr(
        scheduling_module,
        "find_technician_for_requested_slot",
        lambda appointment_date, requested_slot: (
            {
                "technician_id": "T103",
                "technician_name": "Technician Three",
                "slot": requested_slot,
            }
            if slots_available
            else None
        ),
    )
    monkeypatch.setattr(
        scheduling_module,
        "find_available_slot",
        lambda appointment_date: None,
    )

    monkeypatch.setattr(
        booking_module,
        "get_visit_appointment",
        lambda visit_id: {
            "technician_id": "T101",
            "slot": "SLOT_2",
            "appointment_date": date.today(),
        },
    )
    monkeypatch.setattr(
        booking_module,
        "reschedule_appointment",
        lambda **kwargs: booking_calls.append(("reschedule", kwargs)) or True,
    )
    monkeypatch.setattr(
        booking_module,
        "assign_waiting_customer_to_slot",
        lambda **kwargs: booking_calls.append(("waiting", kwargs))
        or {"customer_id": "C111"},
    )

    monkeypatch.setattr(
        persistence_module,
        "save_call_transcript",
        lambda state: persistence_calls.append(
            ("transcript", state.copy())
        ) or "transcript-test-id",
    )
    monkeypatch.setattr(
        persistence_module,
        "save_extracted_details",
        lambda state: persistence_calls.append(
            ("details", state.copy())
        ) or "details-test-id",
    )
    monkeypatch.setattr(
        persistence_module,
        "save_agent_decision",
        lambda state: persistence_calls.append(
            ("decision", state.copy())
        ) or "decision-test-id",
    )

    initial_state = {
        "customer_id": "C105",
        "visit_id": "V105",
        "customer_input": "3",
        "detail_input": (
            "My refrigerator is not cooling. "
            "I live near City Mall and prefer 10 AM."
        ),
        "transcript": [],
        "do_not_call": False,
        "urgent": False,
        "unclear_details": False,
        "human_handoff": False,
    }

    return initial_state, persistence_calls, booking_calls


def test_customer_rejects_proposed_reschedule_without_booking(monkeypatch):
    initial_state, persistence_calls, booking_calls = (
        prepare_reschedule_workflow(monkeypatch)
    )
    config = {
        "configurable": {
            "thread_id": "pytest-rejected-reschedule-workflow"
        }
    }

    paused = graph.invoke(initial_state, config=config)

    assert paused.get("__interrupt__")
    assert paused["proposed_slot"] == "SLOT_1"

    completed = graph.invoke(
        Command(resume="no"),
        config=config,
    )

    assert completed["reschedule_confirmation"] == "REJECT"
    assert completed["human_handoff"] is False
    assert booking_calls == []
    assert [call[0] for call in persistence_calls] == [
        "transcript",
        "details",
        "decision",
    ]
    assert any(
        entry["message"] == "no"
        for entry in persistence_calls[-1][1]["transcript"]
    )


def test_unclear_reschedule_confirmation_routes_to_human_handoff(monkeypatch):
    initial_state, persistence_calls, booking_calls = (
        prepare_reschedule_workflow(monkeypatch)
    )
    config = {
        "configurable": {
            "thread_id": "pytest-unclear-reschedule-workflow"
        }
    }

    paused = graph.invoke(initial_state, config=config)

    assert paused.get("__interrupt__")

    completed = graph.invoke(
        Command(resume="maybe"),
        config=config,
    )

    assert completed["reschedule_confirmation"] == "UNCLEAR"
    assert completed["next_action"] == "HUMAN_HANDOFF"
    assert completed["human_handoff"] is True
    assert booking_calls == []
    assert [call[0] for call in persistence_calls] == [
        "transcript",
        "details",
        "decision",
    ]
    assert any(
        entry["message"] == "maybe"
        for entry in persistence_calls[-1][1]["transcript"]
    )


def test_no_available_slots_routes_to_human_handoff(monkeypatch):
    initial_state, persistence_calls, booking_calls = (
        prepare_reschedule_workflow(
            monkeypatch,
            slots_available=False,
        )
    )
    config = {
        "configurable": {
            "thread_id": "pytest-no-available-slots-workflow"
        }
    }

    completed = graph.invoke(initial_state, config=config)

    assert not completed.get("__interrupt__")
    assert completed["next_action"] == "HUMAN_HANDOFF"
    assert completed["human_handoff"] is True
    assert "fully booked" in completed["decision_reason"].lower()
    assert booking_calls == []
    assert [call[0] for call in persistence_calls] == [
        "transcript",
        "details",
        "decision",
    ]

