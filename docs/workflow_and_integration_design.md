# Workflow Flow Diagram and Integration Design

## 1. Implemented agent workflow

The following diagram represents the LangGraph workflow implemented in this repository. The calling interaction is currently a text simulation; no real telephony provider is connected.

~~~mermaid
flowchart TD
    A([Start]) --> B{Customer question?}
    B -->|Yes| R[RAG Agent]
    B -->|No| C[Calling Agent]
    R --> Q{Answer found?}
    Q -->|Yes| P[Persistence Agent]
    Q -->|No| H[Human Review / Handoff]
    C --> I{Intent}
    I -->|Confirm or Reschedule| D[Detail Agent]
    I -->|Cancel, Invalid, No Answer, Opt Out, Other| J[Decision Agent]
    D --> U{Urgent or unclear?}
    U -->|Yes| J
    U -->|No, reschedule with preferred time| S[Scheduling Agent]
    U -->|Otherwise| J
    S --> V{Slot available or alternative?}
    V -->|Yes| K[Reschedule Confirmation]
    V -->|No| J
    K --> W{Customer response}
    W -->|Accept| E[Booking Agent]
    W -->|Reject| P
    W -->|Unclear| H
    E --> P
    J --> X{Human handoff required?}
    X -->|Yes| H
    X -->|No| P
    H --> P
    P --> Z([End])
~~~

### Workflow responsibilities

| Component | Responsibility |
|---|---|
| Calling Agent | Classifies confirm, cancel, reschedule, invalid input, no answer and opt-out responses. |
| Detail Agent | Extracts appliance problem, landmark, preferred time, language and safety/clarity flags. |
| Scheduling Agent | Checks requested availability and proposes an alternative when possible. |
| Reschedule Confirmation Agent | Pauses the graph and waits for customer acceptance or rejection. |
| Booking Agent | Applies the accepted reschedule and handles waiting-list allocation. |
| Decision Agent | Determines the next action and provides a decision reason. |
| RAG Agent | Answers supported FAQ questions using the knowledge base. |
| Human Review | Marks cases requiring human intervention. |
| Persistence Agent | Saves transcript, extracted details and decision records. |

The graph uses shared state, conditional routing, and a LangGraph in-memory checkpointer for pause/resume confirmation. PostgreSQL and MongoDB persist operational and conversation records respectively.

## 2. One-page integration design (proposed)

### Objective and system boundary

Connect the Shramii Voice AI Agent to an existing home-appliance booking platform so that scheduled customers can confirm, cancel or reschedule repair visits. The booking platform remains the system of record for customers, visits, technicians and appointments. The AI service orchestrates customer interaction and requests changes through authenticated APIs.

**Current prototype:** text-based interaction and mock data.

**Proposed production integration:** telephony provider, booking-platform APIs, webhooks and durable workflow execution.

### High-level integration

~~~mermaid
flowchart LR
    BP[Existing Booking Platform] -->|Visit events / webhook| API[Integration API]
    API --> Q[Job Queue]
    Q --> ORCH[AI Agent Service / LangGraph]
    ORCH --> TEL[Telephony Provider]
    TEL <-->|Call status and customer responses| ORCH
    ORCH -->|Read availability / request booking changes| BP
    BP -->|API response / webhook| ORCH
    ORCH --> PG[(PostgreSQL)]
    ORCH --> MG[(MongoDB)]
    ORCH --> LS[LangSmith Observability]
    ORCH --> HR[Human Support Queue]
~~~

### API contract (proposed)

| Method and endpoint | Purpose |
|---|---|
| POST /api/agent/call-jobs | Enqueue confirmation calls for eligible upcoming visits. |
| GET /api/visits/{visitId} | Retrieve visit and customer details. |
| GET /api/technicians/availability?date={date} | Retrieve technician slot availability. |
| POST /api/visits/{visitId}/reschedule | Request an appointment change after customer confirmation. |
| POST /api/visits/{visitId}/cancel | Cancel a visit after validated customer intent. |
| POST /api/webhooks/booking-events | Receive booking created, updated or cancelled events. |
| POST /api/webhooks/telephony-events | Receive call initiated, answered, completed or failed events. |

All endpoints are illustrative integration contracts, not routes currently implemented in this prototype. Production requests should use service authentication, authorization, input validation and request IDs.

### Webhook and event flow

1. The booking platform emits an event for a visit requiring confirmation.
2. The integration API validates the event and stores/enqueues a job.
3. The worker retrieves visit context and starts the agent workflow.
4. The telephony provider reports call status and delivers customer input.
5. The agent classifies the response, collects details and checks availability.
6. For a confirmed reschedule, the agent calls the booking API with an idempotency key.
7. The booking platform returns the final appointment status and may emit an appointment-updated webhook.
8. The agent persists the outcome and sends unresolved cases to human support.

### Data ownership

| Store / table or collection | Responsibility |
|---|---|
| Booking platform: customers, visits, technicians, appointments | Authoritative operational records. |
| PostgreSQL: call_responses, waiting_list, appointment_schedules | Agent-side call outcomes, waiting-list and schedule data in this prototype; production ownership should be agreed with the platform. |
| MongoDB: call_transcripts | Conversation history. |
| MongoDB: extracted_details | Structured details extracted from customer responses. |
| MongoDB: agent_decisions | Decisions, reasons, RAG outcomes and handoff records. |

The booking platform should remain authoritative for appointment state in production. The agent's local records should retain references and synchronization status rather than silently overriding platform data.

### Failure handling and safeguards

- **Duplicate webhook:** Verify the provider signature and deduplicate using the event ID.
- **Repeated booking request:** Use an idempotency key based on the visit and requested operation; return the existing result for a retry.
- **Booking API unavailable:** Retry transient failures with exponential backoff and a bounded retry count. Keep the job pending; do not tell the customer the booking succeeded until confirmed.
- **Slot conflict:** Re-fetch availability and offer another slot, or route to a human.
- **Call unanswered or telephony failure:** Record the attempt and status; apply a configured retry policy and maximum attempt limit.
- **Urgent, unclear or unsupported request:** Stop automated booking changes and create a human-support task with the transcript and reason.
- **Database or worker failure:** Use durable job storage, transaction boundaries and replay-safe processing. Alert operators for exhausted retries.
- **Privacy and security:** Encrypt data in transit and at rest, restrict access by role, store secrets outside source control, and apply retention rules to recordings and transcripts.

### Production considerations

Use a durable queue and persistent LangGraph checkpointer so work survives process restarts. Add structured logs, metrics, trace IDs, audit records and operational alerts. Monitor call completion, API failure rates, duplicate-event counts, booking conflicts and human-handoff volume.

**Integration principle:** the AI agent recommends and orchestrates actions; the booking platform validates and commits authoritative appointment changes.
