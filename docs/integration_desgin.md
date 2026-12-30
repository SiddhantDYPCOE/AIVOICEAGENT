# Shramii Voice AI Agent — Integration Design

## 1. Objective and boundary

Integrate the Shramii agent with an existing home-appliance booking platform to confirm, cancel or reschedule upcoming repair visits. The booking platform remains the source of truth for customers, technicians and appointment status. The AI service manages customer interaction, decision-making and orchestration.

**Current prototype:** text-based call simulation, LangGraph orchestration, database persistence and RAG.  
**Proposed integration:** live telephony, authenticated platform APIs, webhooks and durable background processing. The API paths below are illustrative contracts, not currently implemented endpoints.

## 2. Proposed integration architecture

~~~mermaid
flowchart LR
    BP[Existing booking platform] -->|Visit events / webhook| WH[Integration API]
    WH --> Q[Durable job queue]
    Q --> W[Agent worker / LangGraph]
    W <-->|Call and status events| TEL[Telephony provider]
    W -->|Read visit and availability| BP
    W -->|Confirmed booking change| BP
    BP -->|Result / event| W
    W --> PG[(PostgreSQL)]
    W --> MG[(MongoDB)]
    W --> LS[LangSmith]
    W --> HR[Human support queue]
~~~

## 3. Proposed API contract

| Method and endpoint | Purpose |
|---|---|
| `POST /api/agent/call-jobs` | Enqueue eligible upcoming visits for customer confirmation. |
| `GET /api/visits/{visitId}` | Retrieve visit and customer context. |
| `GET /api/technicians/availability?date={date}` | Retrieve available technician slots. |
| `POST /api/visits/{visitId}/reschedule` | Request an appointment change after customer acceptance. |
| `POST /api/visits/{visitId}/cancel` | Request cancellation after validated customer intent. |
| `POST /api/webhooks/booking-events` | Receive appointment created, updated or cancelled events. |
| `POST /api/webhooks/telephony-events` | Receive call initiated, answered, completed or failed events. |

Use authenticated service-to-service requests, scoped authorization, schema validation, correlation IDs and idempotency keys. Webhook signatures must be verified before processing.

## 4. Event and request sequence

1. The booking platform identifies an upcoming visit that requires confirmation and sends a signed event.
2. The integration API validates and deduplicates the event, then places a call job on a durable queue.
3. A worker loads visit context and starts a LangGraph workflow with a unique call/workflow identifier.
4. The telephony provider initiates the call and sends call status and customer input events.
5. The agent classifies the customer's intent, extracts required details and checks appointment availability.
6. For rescheduling, the customer is told the proposed slot and must explicitly accept before any booking update is submitted.
7. The agent sends the accepted change to the booking platform with an idempotency key.
8. The platform validates availability, commits the change and returns the authoritative appointment result.
9. The workflow persists the outcome and sends unresolved cases to the human-support queue.

## 5. Data ownership and mapping

| Data | System of record / use |
|---|---|
| Customer, visit, technician and appointment | Existing booking platform; authoritative operational records. |
| Call attempt and integration job status | Integration service / PostgreSQL. |
| Scheduling and waiting-list records | Current prototype's PostgreSQL models; production ownership and synchronization must be agreed with the platform. |
| Transcript | MongoDB `call_transcripts` collection. |
| Extracted customer details | MongoDB `extracted_details` collection. |
| Agent outcome and escalation reason | MongoDB `agent_decisions` collection. |
| Workflow execution traces | LangSmith, when tracing is enabled. |

Persist external platform identifiers and synchronization status. Do not treat an agent-side record as proof that the platform committed an appointment change.

## 6. Failure handling

| Failure | Required behavior |
|---|---|
| Duplicate webhook delivery | Verify signature and deduplicate by provider event ID. |
| Repeated reschedule request | Use an idempotency key tied to visit and operation; return the prior result rather than applying it twice. |
| Booking API timeout or 5xx | Retry transient errors with exponential backoff and bounded attempts. Do not announce success until the platform confirms it. |
| Slot conflict | Refresh availability and offer an alternative; otherwise create a human-support task. |
| Call unanswered / telephony error | Record the attempt and apply a configured retry limit and contact policy. |
| Urgent, unclear or unsupported request | Stop automated changes and escalate with transcript, context and reason. |
| Worker or database outage | Keep jobs in durable storage, use replay-safe processing and alert when retries are exhausted. |

## 7. Security and operational controls

- Encrypt traffic with TLS and protect stored data at rest.
- Store credentials in a secret manager or protected environment configuration; never commit secrets.
- Apply least-privilege service accounts and role-based access.
- Minimize personal data in logs and define transcript/recording retention and deletion policies.
- Record audit events for call attempts, customer consent, booking requests and platform responses.
- Monitor call completion, webhook failures, queue age, booking conflicts, retries and human-handoff volume.
- Use correlation IDs to connect telephony events, workflow execution, platform API calls and LangSmith traces.

## 8. Production rollout

Start with a sandbox booking-platform API and test tenant. Validate webhook authentication, duplicate delivery, API timeout, slot conflict and retry behavior before enabling real calls. Roll out to a small controlled cohort, monitor outcomes, and retain a human fallback.

**Integration principle:** the AI agent recommends and orchestrates actions; the booking platform validates and commits authoritative appointment changes.
