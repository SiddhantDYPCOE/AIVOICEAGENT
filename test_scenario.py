"""
Run only the 8 assignment-required Shramii scenarios.

Usage (from the project root):
    python test_scenario.py

This runner selects the existing pytest tests for the required scenarios.
It does not run the full test suite.
"""

import sys

import pytest


SCENARIO_TESTS = [
    # 1. Invalid keypad input
    "tests/test_calling_agent.py::test_calling_agent_classifies_keypad_input",

    # 2. Customer does not answer
    "tests/test_calling_agent.py::test_calling_agent_handles_no_answer",

    # 3. Customer opts out of calls
    "tests/test_calling_agent.py::test_calling_agent_respects_opt_out",

    # 4. Customer initially confirms but says they are unavailable
    "tests/test_detail_agent.py::test_detail_agent_changes_intent_when_customer_is_unavailable",

    # 5. Customer gives a vague preferred time
    "tests/test_scheduling_agent.py::test_scheduling_agent_hands_off_when_time_cannot_be_mapped",

    # 6. All appointment slots are full
    "tests/test_scheduling_agent.py::test_scheduling_agent_hands_off_when_all_slots_are_full",

    # 7. Customer reports a burning smell
    "tests/test_detail_agent.py::test_detail_agent_detects_urgent_keywords_even_if_model_misses_them",

    # 8. Unsupported knowledge-base question
    "tests/test_rag_agent.py::test_qa_agent_does_not_call_llm_when_retrieval_returns_nothing",
]


def main() -> int:
    print("\n" + "=" * 72)
    print("SHRAMII VOICE AI AGENT - 8 REQUIRED ASSIGNMENT SCENARIOS")
    print("=" * 72)

    for number, test_path in enumerate(SCENARIO_TESTS, start=1):
        print(f"{number}. {test_path.split('::')[-1]}")

    print("\nRunning only the eight selected scenario tests...\n")

    # -v shows each selected test and its PASS/FAIL status.
    # --tb=short keeps failure output readable during the demo.
    return int(pytest.main(["-v", "--tb=short", *SCENARIO_TESTS]))


if __name__ == "__main__":
    sys.exit(main())
