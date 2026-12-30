from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from app.agents.reschedule_confirmation_agent import reschedule_confirmation_agent
from app.graph.state import AgentState


def build_confirmation_graph():
    builder = StateGraph(AgentState)
    builder.add_node("confirm", reschedule_confirmation_agent)
    builder.add_edge(START, "confirm")
    builder.add_edge("confirm", END)
    return builder.compile(checkpointer=MemorySaver())


def test_reschedule_confirmation_pauses_and_resumes_with_acceptance():
    graph = build_confirmation_graph()
    config = {"configurable": {"thread_id": "pytest-accept-confirmation"}}

    paused = graph.invoke(
        {
            "proposed_slot": "SLOT_4",
            "assigned_technician": "T103",
            "transcript": [],
        },
        config=config,
    )

    assert paused.get("__interrupt__")
    assert paused["__interrupt__"][0].value["expected_response"] == "ACCEPT or REJECT"

    resumed = graph.invoke(Command(resume="yes"), config=config)

    assert resumed["reschedule_confirmation"] == "ACCEPT"
    assert resumed["transcript"][0]["message"] == "yes"


def test_reschedule_confirmation_resumes_with_rejection():
    graph = build_confirmation_graph()
    config = {"configurable": {"thread_id": "pytest-reject-confirmation"}}

    paused = graph.invoke(
        {
            "proposed_slot": "SLOT_2",
            "assigned_technician": "T101",
            "transcript": [],
        },
        config=config,
    )
    assert paused.get("__interrupt__")

    resumed = graph.invoke(Command(resume="nahi"), config=config)

    assert resumed["reschedule_confirmation"] == "REJECT"


def test_reschedule_confirmation_marks_unrecognized_response_unclear():
    graph = build_confirmation_graph()
    config = {"configurable": {"thread_id": "pytest-unclear-confirmation"}}

    graph.invoke(
        {
            "proposed_slot": "SLOT_1",
            "assigned_technician": "T102",
            "transcript": [],
        },
        config=config,
    )

    resumed = graph.invoke(Command(resume="maybe"), config=config)

    assert resumed["reschedule_confirmation"] == "UNCLEAR"
