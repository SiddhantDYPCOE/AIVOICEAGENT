
from datetime import datetime, timezone
from typing import Any

from app.database.mongodb import get_collection


def save_call_transcript(state: dict[str, Any]) -> str:

    collection = get_collection("call_transcripts")

    document = {
        "customer_id": state.get("customer_id"),
        "visit_id": state.get("visit_id"),
        "call_status": state.get("call_status"),
        "transcript": state.get("transcript", []),
        "created_at": datetime.now(timezone.utc)
    }

    result = collection.insert_one(document)

    return str(result.inserted_id)


def save_extracted_details(state: dict[str, Any]) -> str:

    collection = get_collection("extracted_details")

    document = {
        "customer_id": state.get("customer_id"),
        "visit_id": state.get("visit_id"),
        "appliance_problem": state.get("appliance_problem"),
        "landmark": state.get("landmark"),
        "preferred_time": state.get("preferred_time"),
        "language": state.get("language"),
        "urgent": state.get("urgent", False),
        "unclear_details": state.get("unclear_details", False),
        "created_at": datetime.now(timezone.utc)
    }

    result = collection.insert_one(document)

    return str(result.inserted_id)


def save_agent_decision(state: dict[str, Any]) -> str:

    collection = get_collection("agent_decisions")

    document = {
        "customer_id": state.get("customer_id"),
        "visit_id": state.get("visit_id"),

        # Decision information
        "intent": state.get("intent"),
        "next_action": state.get("next_action"),
        "decision_reason": state.get("decision_reason"),
        "human_handoff": state.get("human_handoff", False),

        # RAG information
        "customer_question": state.get("customer_question"),
        "rag_answer": state.get("rag_answer"),
        "rag_answerable": state.get("rag_answerable"),
        "rag_reason": state.get("rag_reason"),

        "created_at": datetime.now(timezone.utc)
    }

    result = collection.insert_one(document)

    return str(result.inserted_id)


def find_human_handoffs(limit: int = 10) -> list[dict[str, Any]]:

    collection = get_collection("agent_decisions")

    return list(
        collection.find(
            {"human_handoff": True}
        ).sort("created_at", -1).limit(limit)
    )
