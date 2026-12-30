import json
from functools import lru_cache
from pathlib import Path
from typing import Optional, Literal

from pydantic import BaseModel, Field

from app.graph.state import AgentState
from app.core.llm import get_llm


class RepairDetails(BaseModel):
    appliance_problem: Optional[str] = Field(
        default=None,
        description="The appliance issue described by the customer."
    )

    landmark: Optional[str] = Field(
        default=None,
        description="Address landmark or location details provided by the customer."
    )

    preferred_time: Optional[str] = Field(
        default=None,
        description="The customer's preferred technician visit time."
    )

    language: Literal["English", "Hindi", "Marathi", "Unknown"] = Field(
        description="The language used by the customer."
    )

    urgent: bool = Field(
        default=False,
        description="True if the customer describes a potentially urgent or dangerous issue."
    )

    unclear_details: bool = Field(
        default=False,
        description="True if important information is ambiguous or cannot be confidently extracted."
    )


@lru_cache(maxsize=1)
def load_training_examples() -> list[dict]:
    dataset_path = (
        Path(__file__).resolve().parents[2]
        / "samples"
        / "training_data.jsonl"
    )

    with dataset_path.open(encoding="utf-8") as dataset_file:
        return [
            json.loads(line)
            for line in dataset_file
            if line.strip()
        ]


def format_training_examples() -> str:
    examples = load_training_examples()
    formatted_examples = []

    for index, example in enumerate(examples, start=1):
        formatted_examples.append(
            f"Example {index}:\n"
            f"Customer message: {example['input']}\n"
            f"Expected extracted details: "
            f"{json.dumps(example['output'], ensure_ascii=False)}"
        )

    return "\n\n".join(formatted_examples)


def detail_agent(state: AgentState) -> dict:

    customer_input = state.get("detail_input", "").strip()

    if not customer_input:
        return {
            "human_handoff": True,
            "decision_reason": "Customer details were not provided."
        }

    llm = get_llm()
    structured_llm = llm.with_structured_output(RepairDetails)

    examples = format_training_examples()

    prompt = f"""
    You are a repair appointment assistant.

    Extract the following information from the customer's message:

    1. Appliance problem
    2. Address landmark
    3. Preferred visit time
    4. Language used (English, Hindi, Marathi, or Unknown)
    5. Whether the issue is urgent or potentially dangerous
    6. Whether important details are unclear

    Rules:
    - The customer may speak English, Hindi, or Marathi.
    - Understand informal language.
    - Use the examples as guidance for the expected extraction format.
    - Do not copy example values into the customer's result.
    - Do not invent missing information.
    - Use null for information not provided.
    - Mark unclear_details as true if the customer gives an uncertain,
      vague, or non-specific visit time.
    - Examples of vague times include:
      "sometime after lunch", "maybe in the evening",
      "whenever possible", "around afternoon",
      "not sure about the time".
    - Do not treat a vague time as a confirmed appointment slot.
    - Treat burning smells, smoke, sparks, and similar danger indicators as urgent.

    Training examples:
    {examples}

    Now extract details from this new customer message.
    Customer message:
    {customer_input}
    """

    try:
        details = structured_llm.invoke(prompt)

        # 1. Detect urgent repair issues
        problem_text = (
            f"{customer_input} {details.appliance_problem or ''}"
        ).lower()

        urgent_keywords = [
            "burning smell",
            "burning",
            "smoke",
            "sparks",
            "fire",
            "electric shock",
            "electrical shock",
            "gas leak",
            "gas smell"
        ]

        is_urgent = details.urgent or any(
            keyword in problem_text
            for keyword in urgent_keywords
        )

        # 2. Detect customer availability changes
        availability_phrases = [
            "not be home",
            "won't be home",
            "will not be home",
            "not at home",
            "not available",
            "won't be available",
            "will not be available",
            "cannot be home",
            "can't be home",
            "cannot make it",
            "can't make it",
            "will be away",
            "ghar par nahi rahunga",
            "ghar pe nahi rahunga",
            "ghar par nahi rahungi",
            "ghar pe nahi rahungi",
            "available nahi hoon",
            "kal nahi aa paunga",
            "kal nahi aa paungi"
        ]

        normalized_input = customer_input.lower()

        availability_changed = any(
            phrase in normalized_input
            for phrase in availability_phrases
        )

        updated_intent = (
            "RESCHEDULE"
            if availability_changed
            else state.get("intent")
        )

        return {
            "intent": updated_intent,
            "appliance_problem": details.appliance_problem,
            "landmark": details.landmark,
            "preferred_time": details.preferred_time,
            "language": details.language,
            "urgent": is_urgent,
            "human_handoff": is_urgent,
            "unclear_details": details.unclear_details,
            "decision_reason": (
                "Potentially urgent repair issue detected."
                if is_urgent
                else (
                    "Customer is unavailable tomorrow and requested rescheduling."
                    if availability_changed
                    else None
                )
            ),
            "transcript": [
                {
                    "speaker": "AGENT",
                    "message": "Please describe the appliance problem, your nearby landmark, and your preferred visit time."
                },
                {
                    "speaker": "CUSTOMER",
                    "message": customer_input
                }
            ]
        }

    except Exception as error:
        return {
            "human_handoff": True,
            "decision_reason": f"Detail extraction failed: {str(error)}"
        }
