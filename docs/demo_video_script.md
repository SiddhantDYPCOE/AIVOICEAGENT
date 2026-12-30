# Shramii Voice AI Agent — 3-Minute Demo Script

## Recording objective

Demonstrate the implemented workflow, its rescheduling and human-handoff behavior, persistence, and LangSmith observability in approximately three minutes.

**Important:** This document is a recording plan. The video itself must be recorded separately and submitted as a video file or shareable link.

## Before recording

- Start from the project root with the virtual environment activated.
- Confirm MongoDB and required environment variables are configured.
- Keep the LangSmith project open in a browser tab.
- Prepare the successful rescheduling workflow and unsupported RAG question demonstration.
- Close unrelated tabs and hide secrets, API keys, database credentials, and personal information.
- Use the latest passing test result: 73 passed.

## Timed recording plan

| Time | What to show | Suggested narration |
|---|---|---|
| 0:00–0:20 | Project title, repository, and folder structure | “This is Shramii Voice AI Agent, a multi-agent voice-call workflow designed to handle appointment confirmation, cancellation, rescheduling, customer details, and common questions.” |
| 0:20–0:45 | Open the LangGraph workflow and show the agent nodes and conditional routes | “The workflow is orchestrated with LangGraph. Separate agents handle calling intent, detail extraction, scheduling, customer confirmation, booking, decisions, RAG, and persistence. Conditional routing determines the next step.” |
| 0:45–1:35 | Run the successful rescheduling demonstration. Show customer selection, extracted details, proposed slot, pause, customer acceptance, and final result | “In this example, the customer requests rescheduling. The detail agent extracts the appliance issue and preferred time. The scheduler finds an available technician and slot. The workflow pauses to ask the customer for confirmation. After the customer accepts, the booking agent reschedules the appointment and handles the released slot.” |
| 1:35–2:05 | Run the unsupported RAG question demonstration and show the human-handoff result | “The RAG workflow answers only when relevant knowledge-base information is retrieved. When the customer asks an unrelated question, the system does not invent an answer. It routes the request to human support.” |
| 2:05–2:35 | Open LangSmith and show the successful rescheduling trace and unsupported-question trace | “LangSmith provides execution traces so we can inspect the agent workflow, node execution, and routing for both a successful reschedule and an unsupported question.” |
| 2:35–3:00 | Show pytest output and repository submission files | “The automated test suite currently contains 73 passing tests. The repository also includes the training examples, evaluation script, setup instructions, workflow diagram, integration design, and test-case results.” |

## Demonstrations and evidence

### 1. Successful rescheduling

Use the working rescheduling workflow. Show these important stages:

1. Customer selects rescheduling.
2. Detail extraction identifies the repair issue and preferred time.
3. Scheduling proposes an available slot and technician.
4. LangGraph pauses for customer confirmation.
5. Customer accepts.
6. Booking agent updates the appointment.
7. Persistence records the transcript, extracted details, and decision.

Do not present mocked test dependencies as live production booking integrations. If showing the automated end-to-end test, identify it as a test using mocked external LLM/database operations.

### 2. Unsupported RAG question

Run:

```powershell
python test_rag_unknown.py
```

Show that the question is marked unanswerable and routed to `HUMAN_HANDOFF`. The script writes the workflow result to MongoDB and can generate a LangSmith trace when tracing is enabled.

### 3. LangSmith traces

Show two separate traces:

- Successful rescheduling workflow.
- Unsupported RAG question routed to human handoff.

Make sure the trace names, workflow execution, and final outcomes are readable. Do not expose API keys or other secrets.

### 4. Automated tests

Run:

```powershell
python -m pytest -v
```

Show the final summary:

```text
73 passed
```

## Recording checklist

- [ ] Video is approximately three minutes.
- [ ] Project and architecture are introduced.
- [ ] Successful rescheduling, including pause and resume, is demonstrated.
- [ ] Unsupported RAG question reaches human handoff.
- [ ] Both LangSmith traces are shown.
- [ ] Automated test result is shown.
- [ ] No credentials, tokens, or private information are visible.
- [ ] Video is uploaded and its shareable link is included in the submission.

## Submission note

This script does not itself satisfy the video deliverable. Record the actual demonstration, upload the video to the submission's accepted hosting platform, and provide the shareable link. Include the two LangSmith trace links separately if the submission form requests them.
