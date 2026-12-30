"""
Manual integration test for an unsupported RAG question.

Run from the project root:
    python test_rag_unknown.py

This executes the real LangGraph workflow and writes the transcript and
human-handoff decision to MongoDB. Configure LangSmith environment variables
in .env to capture the trace.
"""

import os
from uuid import uuid4

from dotenv import load_dotenv

from app.graph.workflow import graph


load_dotenv()

QUESTION = "Explain quantum entanglement and the theory of black holes."

initial_state = {
    "customer_id": "C_RAG_TEST",
    "visit_id": f"V_RAG_TEST_{uuid4().hex[:8]}",
    "customer_question": QUESTION,
    "transcript": [],
    "human_handoff": False,
    "urgent": False,
    "unclear_details": False,
    "do_not_call": False,
}

config = {
    "configurable": {
        # A unique thread ID keeps this test run separate from earlier runs.
        "thread_id": f"rag-unknown-{uuid4().hex}",
    }
}


print("=" * 60)
print("UNSUPPORTED RAG QUESTION — WORKFLOW INTEGRATION TEST")
print("=" * 60)
print("Question:", QUESTION)

if os.getenv("LANGCHAIN_TRACING_V2", "").lower() != "true":
    print(
        "WARNING: LANGCHAIN_TRACING_V2 is not set to true. "
        "The workflow can still run, but LangSmith tracing may be disabled."
    )

result = graph.invoke(initial_state, config=config)

print("\nFINAL WORKFLOW RESULT")
print("-" * 60)
print("RAG answerable:", result.get("rag_answerable"))
print("RAG answer:", result.get("rag_answer"))
print("RAG reason:", result.get("rag_reason"))
print("Next action:", result.get("next_action"))
print("Human handoff:", result.get("human_handoff"))
print("Decision reason:", result.get("decision_reason"))
print("\nTranscript:")
for entry in result.get("transcript", []):
    print(f'{entry.get("speaker")}: {entry.get("message")}')

# These assertions verify that the unsupported question reached human review.
assert result.get("rag_answerable") is False, (
    "Expected the RAG agent to mark this question as unanswerable."
)
assert result.get("human_handoff") is True, (
    "Expected the workflow to request human handoff."
)
assert result.get("next_action") == "HUMAN_HANDOFF", (
    "Expected next_action to be HUMAN_HANDOFF."
)

print("\nPASS: Unsupported question was routed to human handoff.")
print("Check the MongoDB agent_decisions and call_transcripts collections.")
print("Check the LangSmith project for this run's trace.")
