import pytest

from app.agents.calling_agent import calling_agent


@pytest.mark.parametrize(
    ("customer_input", "expected_intent"),
    [
        ("1", "CONFIRM"),
        ("2", "CANCEL"),
        ("3", "RESCHEDULE"),
        (" 1 ", "CONFIRM"),
        (" 2 ", "CANCEL"),
        (" 3 ", "RESCHEDULE"),
        ("7", "INVALID_INPUT"),
        ("hello", "INVALID_INPUT"),
    ],
)
def test_calling_agent_classifies_keypad_input(customer_input, expected_intent):
    result = calling_agent({"customer_input": customer_input})

    assert result["intent"] == expected_intent
    assert result["call_status"] == "ANSWERED"
    assert result["customer_choice"] == customer_input.strip()
    assert len(result["transcript"]) == 3


@pytest.mark.parametrize("customer_input", [None, "", "   "])
def test_calling_agent_handles_no_answer(customer_input):
    result = calling_agent({"customer_input": customer_input})

    assert result["intent"] == "NO_RESPONSE"
    assert result["call_status"] == "NO_ANSWER"
    assert result["customer_choice"] is None
    assert result["transcript"][1]["message"] == "No response"


@pytest.mark.parametrize(
    "customer_input",
    [
        "Do not call me again",
        "Don't call me",
        "Stop calling me",
        "Do not contact me",
    ],
)
def test_calling_agent_respects_opt_out(customer_input):
    result = calling_agent({"customer_input": customer_input})

    assert result["intent"] == "DO_NOT_CALL"
    assert result["do_not_call"] is True
    assert result["human_handoff"] is False
    assert customer_input in result["transcript"][1]["message"]
