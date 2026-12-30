import json
from pathlib import Path

from app.agents.detail_agent import detail_agent


DATASET_PATH = Path(__file__).parent / "training_data.jsonl"
FIELDS_TO_COMPARE = (
    "appliance_problem",
    "landmark",
    "preferred_time",
    "language",
    "urgent",
    "unclear_details",
)


def load_examples():
    with DATASET_PATH.open(encoding="utf-8") as dataset_file:
        return [json.loads(line) for line in dataset_file if line.strip()]


def main():
    examples = load_examples()
    passed = 0

    print(f"Evaluating {len(examples)} training examples...\n")

    for index, example in enumerate(examples, start=1):
        expected = example["output"]

        actual = detail_agent({
            "intent": "CONFIRM",
            "detail_input": example["input"],
        })

        mismatches = []
        for field in FIELDS_TO_COMPARE:
            if actual.get(field) != expected.get(field):
                mismatches.append(
                    f"  {field}: expected={expected.get(field)!r}, "
                    f"actual={actual.get(field)!r}"
                )

        if mismatches:
            print(f"Example {index}: FAIL")
            print("\n".join(mismatches))
        else:
            passed += 1
            print(f"Example {index}: PASS")

    print(f"\nResult: {passed}/{len(examples)} examples matched exactly.")
    print("Note: LLM outputs can vary, so review mismatches rather than treating")
    print("every wording difference as a model failure.")


if __name__ == "__main__":
    main()
