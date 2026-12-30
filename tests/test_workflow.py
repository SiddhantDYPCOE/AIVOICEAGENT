from app.graph.workflow import (
    route_from_start,
    route_after_rag,
    route_after_call,
    route_after_details,
    route_after_scheduling,
    route_after_scheduling_confirmation,
    route_after_decision,
)


def test_start_routes_customer_question_to_rag():
    assert route_from_start({"customer_question": "What is the inspection cost?"}) == "rag_workflow_agent"


def test_start_routes_regular_call_to_calling_agent():
    assert route_from_start({"customer_question": None}) == "calling_agent"


def test_rag_routes_answerable_question_to_persistence():
    assert route_after_rag({"rag_answerable": True}) == "persistence_agent"


def test_rag_routes_unknown_question_to_human_review():
    assert route_after_rag({"rag_answerable": False}) == "human_review"


def test_call_routes_confirmation_and_reschedule_to_detail_agent():
    assert route_after_call({"intent": "CONFIRM"}) == "detail_agent"
    assert route_after_call({"intent": "RESCHEDULE"}) == "detail_agent"


def test_call_routes_other_intents_to_decision_agent():
    for intent in ("CANCEL", "NO_RESPONSE", "INVALID_INPUT", "DO_NOT_CALL"):
        assert route_after_call({"intent": intent}) == "decision_agent"


def test_detail_routes_urgent_and_unclear_cases_to_decision_agent():
    assert route_after_details({"urgent": True}) == "decision_agent"
    assert route_after_details({"unclear_details": True}) == "decision_agent"


def test_detail_routes_reschedule_with_time_to_scheduler():
    assert route_after_details({
        "intent": "RESCHEDULE",
        "preferred_time": "3 PM",
    }) == "scheduling_agent"


def test_scheduling_routes_available_and_alternative_slots_to_confirmation():
    assert route_after_scheduling({"next_action": "SLOT_AVAILABLE"}) == "reschedule_confirmation_agent"
    assert route_after_scheduling({"next_action": "OFFER_ALTERNATIVE"}) == "reschedule_confirmation_agent"


def test_scheduling_routes_other_results_to_decision_agent():
    assert route_after_scheduling({"next_action": "HUMAN_HANDOFF"}) == "decision_agent"


def test_confirmation_routes_accept_reject_and_unclear():
    assert route_after_scheduling_confirmation({"reschedule_confirmation": "ACCEPT"}) == "booking_agent"
    assert route_after_scheduling_confirmation({"reschedule_confirmation": "REJECT"}) == "persistence_agent"
    assert route_after_scheduling_confirmation({"reschedule_confirmation": "UNCLEAR"}) == "human_review"


def test_decision_routes_based_on_handoff_flag():
    assert route_after_decision({"human_handoff": True}) == "human_review"
    assert route_after_decision({"human_handoff": False}) == "persistence_agent"
