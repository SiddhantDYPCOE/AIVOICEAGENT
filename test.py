
from app.graph.workflow import graph


initial_state = {
    "customer_id": "C101",
    "visit_id": "V101",

    "customer_question": "How much does refrigerator inspection cost?",

    "transcript": [],
    "human_handoff": False,
    "urgent": False,
    "unclear_details": False,
    "do_not_call": False
}


config = {
    "configurable": {
        "thread_id": "langsmith-test-001"
    }
}


print("Starting LangSmith tracing test...")

result = graph.invoke(initial_state, config=config)

print("\nWorkflow completed.")

print("RAG Answer:", result.get("rag_answer"))
print("Next Action:", result.get("next_action"))
print("Human Handoff:", result.get("human_handoff"))
