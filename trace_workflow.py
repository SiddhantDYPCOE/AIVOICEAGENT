"""Run a deterministic end-to-end workflow and create LangSmith traces.

External LLM/database calls are mocked so this script does not modify real
appointments or write test records to PostgreSQL/MongoDB. The actual compiled
LangGraph and agent functions are executed.
"""

import json
import os
import uuid
from datetime import date

from dotenv import load_dotenv
from unittest.mock import patch

# Load .env before importing the graph so LangSmith configuration is available.
load_dotenv()
os.environ.setdefault("LANGSMITH_TRACING", "true")
os.environ.setdefault("LANGSMITH_PROJECT", "shramii-voice-agent")

from app.agents import detail_agent as detail_module
from app.agents import scheduling_agent as scheduling_module
from app.agents import booking_agent as booking_module
from app.agents import persistence_agent as persistence_module
from app.graph.workflow import graph


class FakeStructuredLLM:
    """Provide predictable structured details without calling an external LLM."""

    def __init__(self, response):
        self.response = response

    def with_structured_output(self, schema):
        return self

    def invoke(self, prompt):
        return self.response


class FakeRepairDetails:
    appliance_problem = "Refrigerator is not cooling"
    landmark = "Near City Mall"
    preferred_time = "10 AM"
    language = "English"
    urgent = False
    unclear_details = False


def main():
    thread_id = f"manual-full-workflow-{uuid.uuid4().hex[:8]}"
    config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "customer_id": "C105",
        "visit_id": "V105",
        "customer_input": "3",
        "detail_input": (
            "My refrigerator is not cooling. "
            "I will not be home tomorrow. I prefer 10 AM."
        ),
        "transcript": [],
        "execution_history": [],
        "do_not_call": False,
        "urgent": False,
        "unclear_details": False,
        "human_handoff": False,
    }

    print("\nStarting complete LangGraph workflow...")
    print(f"LangSmith project: {os.getenv('LANGSMITH_PROJECT')}")
    print(f"Thread ID: {thread_id}")

    # Mock external dependencies. The actual graph and agent functions run.
    with (
        patch.object(
            detail_module,
            "get_llm",
            return_value=FakeStructuredLLM(FakeRepairDetails()),
        ),
        patch.object(
            scheduling_module,
            "find_technician_for_requested_slot",
            return_value={
                "technician_id": "T103",
                "technician_name": "Technician Three",
                "slot": "SLOT_1",
            },
        ),
        patch.object(
            booking_module,
            "get_visit_appointment",
            return_value={
                "technician_id": "T101",
                "slot": "SLOT_2",
                "appointment_date": date.today(),
            },
        ),
        patch.object(
            booking_module,
            "reschedule_appointment",
            return_value=True,
        ),
        patch.object(
            booking_module,
            "assign_waiting_customer_to_slot",
            return_value={"customer_id": "C111"},
        ),
        patch.object(
            persistence_module,
            "save_call_transcript",
            return_value="mock-transcript-id",
        ),
        patch.object(
            persistence_module,
            "save_extracted_details",
            return_value="mock-details-id",
        ),
        patch.object(
            persistence_module,
            "save_agent_decision",
            return_value="mock-decision-id",
        ),
    ):
        # First invocation runs until the customer confirmation interrupt.
        paused_state = graph.invoke(initial_state, config=config)

        if not paused_state.get("__interrupt__"):
            raise RuntimeError(
                "The workflow did not pause for customer confirmation. "
                "Check the graph route and input state."
            )

        print("\nWORKFLOW PAUSED FOR CUSTOMER CONFIRMATION")
        print("Proposed slot:", paused_state.get("proposed_slot"))
        print("Assigned technician:", paused_state.get("assigned_technician"))
        print("Resuming with customer response: yes")

        # Resume the same checkpointed graph; no new workflow is started.
        from langgraph.types import Command

        final_state = graph.invoke(
            Command(resume="yes"),
            config=config,
        )

    print("\nFINAL WORKFLOW OUTPUT")
    print(json.dumps(final_state, indent=2, ensure_ascii=False, default=str))

    print("\nAGENT EXECUTION HISTORY")
    for index, agent_name in enumerate(
        final_state.get("execution_history", []),
        start=1,
    ):
        print(f"{index}. {agent_name}")

    if not final_state.get("execution_history"):
        raise RuntimeError(
            "No execution history was returned. Check app/graph/state.py "
            "and app/graph/workflow.py."
        )

    print("\nWorkflow completed. Open the root LangGraph run in LangSmith.")
    print("The thread ID above identifies this run.")


if __name__ == "__main__":
    main()
