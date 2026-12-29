
from app.graph.state import AgentState

from app.database.mongodb_repository import (
    save_call_transcript,
    save_extracted_details,
    save_agent_decision
)


def persistence_agent(state: AgentState) -> dict:

    transcript_id = save_call_transcript(state)

    print("Transcript saved:", transcript_id)

    if any([
        state.get("appliance_problem"),
        state.get("landmark"),
        state.get("preferred_time")
    ]):
        details_id = save_extracted_details(state)

        print("Extracted details saved:", details_id)

    decision_id = save_agent_decision(state)

    print("Agent decision saved:", decision_id)

    return {}
