# Test Case Results

## 1. Test execution summary

The automated test suite was executed locally on Windows with Python 3.13.9 and pytest 9.2.0.

| Metric | Result |
|---|---:|
| Automated tests collected | 73 |
| Tests passed | 73 |
| Tests failed | 0 |
| Overall statement coverage | 73% |

The coverage result was produced with pytest-cov. Coverage is measured over the `app` package and represents executed statements, not a guarantee that the application is defect-free.

## 2. Required scenario results

The following scenarios map the assignment's customer-call and knowledge-base cases to the implementation and available test evidence.

| # | Scenario | Expected behavior | Result | Test evidence |
|---|---|---|---|---|
| 1 | Invalid keypad input | Inputs outside the supported options are classified as invalid rather than being treated as a valid booking choice. | PASS | `tests/test_calling_agent.py::test_calling_agent_classifies_keypad_input` |
| 2 | Customer does not answer | The call is marked `NO_ANSWER`, with intent `NO_RESPONSE`; no customer choice is recorded. | PASS | `tests/test_calling_agent.py::test_calling_agent_handles_no_answer` |
| 3 | Customer opts out of calls | A do-not-call request is recognized, the opt-out flag is set, and the workflow does not request a human handoff for the opt-out itself. | PASS | `tests/test_calling_agent.py::test_calling_agent_respects_opt_out` |
| 4 | Customer initially confirms but then says they are unavailable | The detail extraction agent detects the customer's unavailability and changes the intent to `RESCHEDULE`. | PASS | `tests/test_detail_agent.py::test_detail_agent_changes_intent_when_customer_is_unavailable` |
| 5 | Customer gives a vague preferred time | If the preferred time cannot be mapped to a supported appointment slot, the scheduler requests human assistance instead of guessing a slot. | PASS | `tests/test_scheduling_agent.py::test_scheduling_agent_hands_off_when_time_cannot_be_mapped` |
| 6 | All appointment slots are full | The scheduler does not create a booking and routes the case to human handoff when no alternative slot is available. | PASS | `tests/test_scheduling_agent.py::test_scheduling_agent_hands_off_when_all_slots_are_full`; `tests/test_end_to_end_workflow.py::test_no_available_slots_routes_to_human_handoff` |
| 7 | Customer reports a burning smell | The detail agent detects the urgent repair signal and flags the case for human handoff. | PASS | `tests/test_detail_agent.py::test_detail_agent_detects_urgent_keywords_even_if_model_misses_them` |
| 8 | Customer asks a question that is not supported by the knowledge base | The RAG path does not invent an answer; it marks the question unanswerable and routes it to human handoff. | PASS | `tests/test_rag_agent.py::test_qa_agent_does_not_call_llm_when_retrieval_returns_nothing`; manual integration run: `test_rag_unknown.py` |

## 3. Additional automated validation

Beyond the eight scenarios above, the test suite includes:

- **Rescheduling confirmation:** acceptance, rejection, and unclear responses.
- **End-to-end rescheduling:** the actual compiled LangGraph pauses for customer confirmation, resumes, books the accepted slot, and invokes persistence.
- **Booking failures:** missing information, missing original appointment, and failed rescheduling route to human handoff.
- **Waiting-list handling:** when a reschedule succeeds, the released appointment slot is offered to an eligible waiting customer.
- **Database constraint:** an isolated SQLite test verifies that the database rejects a duplicate technician/date/slot booking.
- **RAG answer generation:** retrieved knowledge-base context is passed to the QA LLM for a supported question.
- **Workflow routing:** conditional edges are tested for regular calls, RAG questions, scheduling, confirmation, and human handoff.

## 4. RAG integration verification

The manual integration script `test_rag_unknown.py` was run with an unsupported question:

> Explain quantum entanglement and the theory of black holes.

Observed result:

- RAG answer: `None`
- RAG reason: no relevant information was found in the knowledge base.
- Next action: `HUMAN_HANDOFF`
- Human handoff: `True`

The run was also checked in MongoDB for persisted transcript/decision records and in LangSmith for its trace. A supported RAG query was separately run and its trace was confirmed in LangSmith.

This manual run is reported separately from pytest because it invokes the real workflow and external services rather than using only isolated test fixtures.

## 5. Reproduction commands

Run the automated test suite from the project root:

```powershell
python -m pytest -v
```

Run the unsupported-question RAG integration check:

```powershell
python test_rag_unknown.py
```

Evaluate the JSONL training examples:

```powershell
python -m samples.evaluate_training_data
```

Validate the JSONL file:

```powershell
python -c "import json; [json.loads(line) for line in open('samples/training_data.jsonl', encoding='utf-8') if line.strip()]; print('JSONL valid')"
```

## 6. Test environment and limitations

- Automated test result: 73 passed, 0 failed.
- Statement coverage: 73% for the `app` package in the reported local run.
- Unit and workflow tests mock external LLM and database operations where isolation is needed.
- The unsupported RAG integration script uses the configured real workflow and external integrations. Its result depends on valid environment configuration and service availability.
- LangSmith traces and MongoDB persistence were manually verified for the supported and unsupported RAG runs.
- The integration design document describes proposed production booking-platform APIs and webhooks; those external platform integrations should not be interpreted as already deployed.

## 7. Conclusion

All 73 automated tests passed in the reported test run. The eight required scenarios are covered by automated tests and/or the documented manual RAG integration check. Additional tests validate rescheduling, waiting-list reassignment, database slot uniqueness, workflow routing, and persistence behavior.
