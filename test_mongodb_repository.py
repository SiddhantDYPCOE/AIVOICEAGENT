
from app.database.mongodb_repository import (
    save_call_transcript,
    save_extracted_details,
    save_agent_decision,
    find_human_handoffs
)

state = {
    "customer_id": "C101",
    "visit_id": "V101",

    "call_status": "ANSWERED",
    "intent": "CONFIRM",

    "transcript": [
        {
            "speaker": "AGENT",
            "message": "Press 1 to confirm your visit."
        },
        {
            "speaker": "CUSTOMER",
            "message": "1"
        }
    ],

    "appliance_problem": "Washing machine making noise",
    "landmark": "Near railway station",
    "preferred_time": "Tomorrow afternoon",
    "language": "English",

    "urgent": False,
    "unclear_details": False,

    "next_action": "HUMAN_HANDOFF",
    "decision_reason": "Technician availability needs manual review.",
    "human_handoff": True
}

try:
    transcript_id = save_call_transcript(state)
    details_id = save_extracted_details(state)
    decision_id = save_agent_decision(state)

    print("Transcript saved:", transcript_id)
    print("Details saved:", details_id)
    print("Decision saved:", decision_id)

    handoffs = find_human_handoffs()

    print("\nHuman handoff records:", len(handoffs))

except Exception as error:
    print("Repository test failed:", error)
