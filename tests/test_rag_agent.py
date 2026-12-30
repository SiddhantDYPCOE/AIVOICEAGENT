from types import SimpleNamespace

from app.agents import rag_agent as rag_workflow_module
from app.rag import qa_agent as qa_module


def test_rag_workflow_agent_returns_supported_answer(monkeypatch):
    monkeypatch.setattr(
        rag_workflow_module,
        "rag_agent",
        lambda question: {
            "answerable": True,
            "answer": "Refrigerator inspection costs INR 299.",
            "reason": None,
        },
    )

    result = rag_workflow_module.rag_workflow_agent({
        "customer_question": "What is the refrigerator inspection cost?"
    })

    assert result["rag_answerable"] is True
    assert result["rag_answer"] == "Refrigerator inspection costs INR 299."
    assert result["next_action"] == "ANSWER_FAQ"
    assert result["human_handoff"] is False


def test_rag_workflow_agent_routes_unknown_question_to_human(monkeypatch):
    monkeypatch.setattr(
        rag_workflow_module,
        "rag_agent",
        lambda question: {
            "answerable": False,
            "answer": None,
            "reason": "No relevant information was found.",
        },
    )

    result = rag_workflow_module.rag_workflow_agent({
        "customer_question": "What is quantum physics?"
    })

    assert result["rag_answerable"] is False
    assert result["next_action"] == "HUMAN_HANDOFF"
    assert result["human_handoff"] is True


def test_qa_agent_does_not_call_llm_when_retrieval_returns_nothing(monkeypatch):
    monkeypatch.setattr(qa_module, "retrieve_documents", lambda question: [])
    monkeypatch.setattr(
        qa_module,
        "get_llm",
        lambda: (_ for _ in ()).throw(AssertionError("LLM should not be called")),
    )

    result = qa_module.rag_agent("Question unrelated to the knowledge base")

    assert result["answerable"] is False
    assert result["answer"] is None
    assert result["human_handoff"] is True


def test_qa_agent_uses_retrieved_context(monkeypatch):
    class FakeLLM:
        def with_structured_output(self, schema):
            return self

        def invoke(self, prompt):
            assert "Refrigerator inspection costs INR 299" in prompt
            return SimpleNamespace(
                answerable=True,
                answer="Refrigerator inspection costs INR 299.",
                reason="",
            )

    monkeypatch.setattr(
        qa_module,
        "retrieve_documents",
        lambda question: [
            SimpleNamespace(page_content="Refrigerator inspection costs INR 299")
        ],
    )
    monkeypatch.setattr(qa_module, "get_llm", lambda: FakeLLM())

    result = qa_module.rag_agent("What does refrigerator inspection cost?")

    assert result["answerable"] is True
    assert result["answer"] == "Refrigerator inspection costs INR 299."
