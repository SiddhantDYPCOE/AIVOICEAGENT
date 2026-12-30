# Shramii Voice AI Agent — Architecture

## 1. Overview

Shramii is a Python-based, multi-agent workflow prototype for handling home-appliance service appointment calls. LangGraph orchestrates specialized agents through a shared state, conditional routing, and a pause/resume interaction for reschedule confirmation.

**Prototype boundary:** customer interaction is currently simulated through text input. The project does not currently integrate a live telephony provider or a real external booking-platform API. Database operations and external LLM calls are isolated in tests where appropriate.

## 2. High-level architecture

~~~mermaid
flowchart TD
    U[Customer input / simulated call] --> G[LangGraph workflow]
    G --> C[Calling Agent]
    G --> R[RAG Workflow Agent]
    C --> D[Detail Agent]
    D --> S[Scheduling Agent]
    S --> RC[Reschedule Confirmation Agent]
    RC --> B[Booking Agent]
    C --> DE[Decision Agent]
    D --> DE
    S --> DE
    R -->|Supported answer| P[Persistence Agent]
    R -->|Unsupported| H[Human Review]
    DE -->|Requires escalation| H
    DE -->|No escalation| P
    RC -->|Accept| B
    RC -->|Reject| P
    RC -->|Unclear| H
    B --> P
    H --> P
    P --> DB[(Persistence layer)]
~~~

## 3. Agent responsibilities

| Agent / component | Responsibility |
|---|---|
| Calling Agent | Interprets keypad/text input as confirmation, cancellation, rescheduling, invalid input, no response or do-not-call. |
| Detail Agent | Uses structured LLM output to extract appliance problem, landmark, preferred time and language; flags urgent or unclear cases. |
| Scheduling Agent | Maps customer time preferences to supported slots, checks availability and offers an alternative when available. |
| Reschedule Confirmation Agent | Pauses the workflow and waits for the customer's acceptance, rejection or unclear response. |
| Booking Agent | Applies an accepted reschedule and attempts to assign a waiting-list customer to the released slot. |
| Decision Agent | Determines the next action, escalation status and decision reason. |
| RAG Workflow Agent | Routes customer questions to retrieval-augmented question answering and marks unsupported questions for human handoff. |
| Human Review | Represents the escalation path for urgent, unclear, unsupported or failed cases. |
| Persistence Agent | Saves transcript, extracted details and agent decision records. |

## 4. Workflow and state management

The graph is defined in `app/graph/workflow.py`. The shared state schema is defined in `app/graph/state.py`.

- The entry router sends customer questions to RAG and regular call interactions to the Calling Agent.
- Conditional edges route intent and extracted details to the relevant agent.
- Rescheduling proceeds through availability lookup and a customer confirmation interrupt before booking.
- Rejection avoids booking; unclear confirmation and unavailable slots route to human review.
- The persistence path records the outcome.

The graph uses LangGraph's in-memory `MemorySaver` checkpointer for the prototype's pause/resume flow. This is suitable for demonstration and tests, but production deployment needs a durable checkpointer so a process restart does not lose an interrupted workflow.

## 5. Data and persistence architecture

~~~mermaid
flowchart LR
    AG[Agent workflow] --> SQL[SQLAlchemy data layer]
    SQL --> PG[(PostgreSQL)]
    AG --> MR[MongoDB repository]
    MR --> MG[(MongoDB)]
    AG --> KB[Knowledge base / retriever]
    KB --> V[(Vector index)]
    AG --> LS[LangSmith tracing]
~~~

- **PostgreSQL:** relational operational records and scheduling-related data accessed through SQLAlchemy models and repository functions.
- **MongoDB:** call transcripts, extracted details and agent decisions.
- **Knowledge base:** source documents are loaded and retrieved for RAG responses.
- **LangSmith:** workflow and LLM tracing when the relevant environment configuration is enabled.

The exact production system of record for appointments must be agreed with the booking-platform owner. In an integrated deployment, the existing booking platform should remain authoritative for appointment changes.

## 6. Technology stack

- Python 3.13
- LangGraph for workflow orchestration and checkpointed interrupts
- LangChain structured output and configured LLM provider
- SQLAlchemy with PostgreSQL for relational data access
- PyMongo for MongoDB persistence
- Retrieval-augmented generation for knowledge-grounded FAQs
- pytest and pytest-cov for automated testing and coverage
- LangSmith for tracing and observability

## 7. Reliability, safety and testing

- Urgent, unclear, unsupported and failed operations can be escalated instead of being treated as successful.
- The booking agent checks for required information and failed rescheduling operations.
- Database constraints protect against duplicate technician/date/slot assignments in the tested schema.
- Unit tests mock external LLM and database calls where isolation is required; end-to-end graph tests exercise actual LangGraph routing and pause/resume behavior.
- The current local test run reported **73 passed**. Coverage is measured separately and should not be interpreted as a correctness guarantee.

## 8. Production gaps

Before real customer deployment, add a telephony adapter, authenticated booking-platform APIs, webhook verification and deduplication, durable queue processing, persistent graph checkpointing, idempotent booking updates, monitoring/alerts, and privacy/retention controls. These are proposed extensions, not claims about current prototype functionality.
