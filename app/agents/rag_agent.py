
from app.graph.state import AgentState
from app.rag.qa_agent import rag_agent


def rag_workflow_agent(state: AgentState) -> dict:

    question = state.get("customer_question")

    if not question:
        return {
            "rag_answerable": False,
            "rag_answer": None,
            "rag_reason": "Customer question was not provided.",
            "human_handoff": True,
            "next_action": "HUMAN_HANDOFF"
        }

    result = rag_agent(question)

    if not result["answerable"]:
        return {
            "rag_answerable": False,
            "rag_answer": None,
            "rag_reason": result["reason"],
            "human_handoff": True,
            "next_action": "HUMAN_HANDOFF",
            "decision_reason": result["reason"],
            "transcript": [
                {
                    "speaker": "CUSTOMER",
                    "message": question
                },
                {
                    "speaker": "AGENT",
                    "message": "I will connect you with our support team for assistance."
                }
            ]
        }

    return {
        "rag_answerable": True,
        "rag_answer": result["answer"],
        "rag_reason": None,
        "human_handoff": False,
        "next_action": "ANSWER_FAQ",
        "transcript": [
            {
                "speaker": "CUSTOMER",
                "message": question
            },
            {
                "speaker": "AGENT",
                "message": result["answer"]
            }
        ]
    }
