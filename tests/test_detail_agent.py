from types import SimpleNamespace

import pytest

from app.agents import detail_agent as detail_module


class FakeStructuredLLM:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error

    def with_structured_output(self, schema):
        return self

    def invoke(self, prompt):
        if self.error:
            raise self.error
        return self.response


def repair_details(**overrides):
    values = {
        "appliance_problem": "Refrigerator is not cooling",
        "landmark": "Near City Mall",
        "preferred_time": "10 AM",
        "language": "English",
        "urgent": False,
        "unclear_details": False,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_detail_agent_extracts_structured_details(monkeypatch):
    monkeypatch.setattr(
        detail_module,
        "get_llm",
        lambda: FakeStructuredLLM(repair_details()),
    )

    result = detail_module.detail_agent({
        "intent": "CONFIRM",
        "detail_input": "My refrigerator is not cooling. I live near City Mall. 10 AM.",
    })

    assert result["appliance_problem"] == "Refrigerator is not cooling"
    assert result["landmark"] == "Near City Mall"
    assert result["preferred_time"] == "10 AM"
    assert result["language"] == "English"
    assert result["urgent"] is False
    assert result["human_handoff"] is False


def test_detail_agent_detects_urgent_keywords_even_if_model_misses_them(monkeypatch):
    monkeypatch.setattr(
        detail_module,
        "get_llm",
        lambda: FakeStructuredLLM(
            repair_details(appliance_problem="Burning smell from refrigerator")
        ),
    )

    result = detail_module.detail_agent({
        "intent": "CONFIRM",
        "detail_input": "There is a burning smell from my refrigerator.",
    })

    assert result["urgent"] is True
    assert result["human_handoff"] is True
    assert result["decision_reason"] == "Potentially urgent repair issue detected."


def test_detail_agent_changes_intent_when_customer_is_unavailable(monkeypatch):
    monkeypatch.setattr(
        detail_module,
        "get_llm",
        lambda: FakeStructuredLLM(repair_details()),
    )

    result = detail_module.detail_agent({
        "intent": "CONFIRM",
        "detail_input": "Actually, I will not be home tomorrow.",
    })

    assert result["intent"] == "RESCHEDULE"
    assert "unavailable tomorrow" in result["decision_reason"]


def test_detail_agent_hands_off_when_details_are_missing():
    result = detail_module.detail_agent({"detail_input": "   "})

    assert result["human_handoff"] is True
    assert result["decision_reason"] == "Customer details were not provided."


def test_detail_agent_hands_off_when_structured_extraction_fails(monkeypatch):
    monkeypatch.setattr(
        detail_module,
        "get_llm",
        lambda: FakeStructuredLLM(error=RuntimeError("model unavailable")),
    )

    result = detail_module.detail_agent({
        "intent": "CONFIRM",
        "detail_input": "My washing machine is making noise.",
    })

    assert result["human_handoff"] is True
    assert "Detail extraction failed" in result["decision_reason"]
