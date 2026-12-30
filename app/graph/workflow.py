
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from app.graph.state import AgentState

from app.agents.calling_agent import calling_agent
from app.agents.detail_agent import detail_agent
from app.agents.decision_agent import decision_agent
from app.agents.scheduling_agent import scheduling_agent
from app.agents.persistence_agent import persistence_agent
from app.agents.reschedule_confirmation_agent import (
    reschedule_confirmation_agent
)
from app.agents.booking_agent import booking_agent
from app.agents.rag_agent import rag_workflow_agent


def track_agent_execution(agent_name: str, agent_function):
    """Wrap a graph node and record its execution in the shared state."""
    def tracked_node(state: AgentState) -> dict:
        result = agent_function(state) or {}
        return {
            **result,
            "execution_history": [agent_name]
        }

    return tracked_node


# Route from START
def route_from_start(state: AgentState) -> str:

    if state.get("customer_question"):
        return "rag_workflow_agent"

    return "calling_agent"


# Route after RAG Agent
def route_after_rag(state: AgentState) -> str:

    if state.get("rag_answerable", False):
        return "persistence_agent"

    return "human_review"


# Route after the initial customer response
def route_after_call(state: AgentState) -> str:
    intent = state.get("intent")

    if intent in ["CONFIRM", "RESCHEDULE"]:
        return "detail_agent"

    return "decision_agent"


# Route after collecting repair details
def route_after_details(state: AgentState) -> str:
    if state.get("urgent", False):
        return "decision_agent"

    if state.get("unclear_details", False):
        return "decision_agent"

    if (
        state.get("intent") == "RESCHEDULE"
        and state.get("preferred_time")
    ):
        return "scheduling_agent"

    return "decision_agent"


# Route after checking slot availability
def route_after_scheduling(state: AgentState) -> str:
    action = state.get("next_action")

    if action in ["OFFER_ALTERNATIVE", "SLOT_AVAILABLE"]:
        return "reschedule_confirmation_agent"

    return "decision_agent"


# Route after customer responds to the proposed slot
def route_after_scheduling_confirmation(state: AgentState) -> str:
    confirmation = state.get("reschedule_confirmation")

    if confirmation == "ACCEPT":
        return "booking_agent"

    if confirmation == "REJECT":
        return "persistence_agent"

    return "human_review"


# Route after Decision Agent
def route_after_decision(state: AgentState) -> str:
    if state.get("human_handoff", False):
        return "human_review"

    return "persistence_agent"


# Human handoff node
def human_review(state: AgentState) -> dict:
    return {
        "next_action": "HUMAN_HANDOFF",
        "human_handoff": True
    }


# Build workflow
workflow = StateGraph(AgentState)


# Register nodes
workflow.add_node(
    "calling_agent",
    track_agent_execution("calling_agent", calling_agent)
)
workflow.add_node(
    "detail_agent",
    track_agent_execution("detail_agent", detail_agent)
)
workflow.add_node(
    "scheduling_agent",
    track_agent_execution("scheduling_agent", scheduling_agent)
)
workflow.add_node(
    "decision_agent",
    track_agent_execution("decision_agent", decision_agent)
)
workflow.add_node(
    "human_review",
    track_agent_execution("human_review", human_review)
)
workflow.add_node(
    "persistence_agent",
    track_agent_execution("persistence_agent", persistence_agent)
)

workflow.add_node(
    "reschedule_confirmation_agent",
    track_agent_execution(
        "reschedule_confirmation_agent",
        reschedule_confirmation_agent
    )
)

workflow.add_node(
    "booking_agent",
    track_agent_execution("booking_agent", booking_agent)
)

# RAG node
workflow.add_node(
    "rag_workflow_agent",
    track_agent_execution("rag_workflow_agent", rag_workflow_agent)
)


# Starting point
workflow.add_conditional_edges(
    START,
    route_from_start,
    {
        "rag_workflow_agent": "rag_workflow_agent",
        "calling_agent": "calling_agent"
    }
)


# RAG routing
workflow.add_conditional_edges(
    "rag_workflow_agent",
    route_after_rag,
    {
        "persistence_agent": "persistence_agent",
        "human_review": "human_review"
    }
)


# Calling Agent routing
workflow.add_conditional_edges(
    "calling_agent",
    route_after_call,
    {
        "detail_agent": "detail_agent",
        "decision_agent": "decision_agent"
    }
)


# Detail Agent routing
workflow.add_conditional_edges(
    "detail_agent",
    route_after_details,
    {
        "scheduling_agent": "scheduling_agent",
        "decision_agent": "decision_agent"
    }
)


# Scheduling Agent routing
workflow.add_conditional_edges(
    "scheduling_agent",
    route_after_scheduling,
    {
        "reschedule_confirmation_agent": "reschedule_confirmation_agent",
        "decision_agent": "decision_agent"
    }
)


# Customer confirmation routing
workflow.add_conditional_edges(
    "reschedule_confirmation_agent",
    route_after_scheduling_confirmation,
    {
        "booking_agent": "booking_agent",
        "persistence_agent": "persistence_agent",
        "human_review": "human_review"
    }
)


# Booking Agent
workflow.add_edge("booking_agent", "persistence_agent")


# Decision Agent routing
workflow.add_conditional_edges(
    "decision_agent",
    route_after_decision,
    {
        "human_review": "human_review",
        "persistence_agent": "persistence_agent"
    }
)


# Final persistence
workflow.add_edge("human_review", "persistence_agent")
workflow.add_edge("persistence_agent", END)


# Checkpointer stores paused workflow state
checkpointer = MemorySaver()


# Compile graph with checkpointing enabled
graph = workflow.compile(checkpointer=checkpointer)
