
from typing import TypedDict, Optional, Literal, Annotated
import operator


class ConversationEntry(TypedDict):
    speaker: Literal["AGENT", "CUSTOMER"]
    message: str


class AgentState(TypedDict):
    # Customer and booking information
    customer_id: str
    visit_id: str

    # Current interaction
    customer_input: Optional[str]
    detail_input: Optional[str]
    agent_response: Optional[str]

    # Calling Agent information
    call_status: Optional[str]
    do_not_call: bool
    customer_choice: Optional[str]
    intent: Optional[str]

    # Detail Agent information
    appliance_problem: Optional[str]
    urgent: bool
    unclear_details: bool
    landmark: Optional[str]
    preferred_time: Optional[str]
    language: Optional[str]

    # Conversation and workflow execution history
    transcript: Annotated[list[ConversationEntry], operator.add]
    execution_history: Annotated[list[str], operator.add]

    # Decision Agent information
    next_action: Optional[str]
    decision_reason: Optional[str]
    human_handoff: bool

    # Scheduling Agent information
    requested_slot: Optional[str]
    assigned_technician: Optional[str]
    proposed_slot: Optional[str]

    # Rescheduling confirmation
    reschedule_confirmation_input: Optional[str]
    reschedule_confirmation: Optional[str]

    # RAG Agent information
    customer_question: Optional[str]
    rag_answer: Optional[str]
    rag_answerable: bool
    rag_reason: Optional[str]