# Database Design – Shramii Voice AI Agent

## 1. PostgreSQL Database

PostgreSQL is used as the primary relational database for managing customers, technicians, repair visits, customer responses, waiting-list entries, and appointment schedules.

The application uses SQLAlchemy ORM for database operations.

### 1.1 Database Tables

| Table | Purpose |
|---|---|
| customers | Stores customer information and do-not-call preferences. |
| technicians | Stores technician details and specializations. |
| visits | Stores customer repair visits and appointment information. |
| waiting_list | Stores customers waiting for available appointment slots. |
| call_responses | Stores customer responses received during calls. |
| appointment_schedules | Stores technician assignments and confirmed appointment slots. |

### 1.2 Table Relationships

- A customer can have multiple repair visits.
- A customer can have multiple waiting-list entries.
- A customer can have multiple call responses.
- Each call response belongs to a customer and a visit.
- Each appointment schedule belongs to one visit and one technician.
- A visit can have only one appointment schedule.

### 1.3 Important Constraints

**Customer uniqueness**

The customer's phone number is unique.

**Visit scheduling uniqueness**

Each visit can have only one appointment schedule through the unique constraint on `visit_id`.

**Technician slot uniqueness**

The following combination must be unique:

`technician_id + appointment_date + slot`

This is enforced through the database constraint:

`uq_technician_date_slot`

It prevents two appointments from being assigned to the same technician, date, and slot.

An additional index, `idx_schedule_date_technician`, supports efficient schedule lookups by date and technician.

### 1.4 SQL Query – Tomorrow's Technician Schedule

```sql
SELECT
    t.id AS technician_id,
    t.name AS technician_name,
    c.name AS customer_name,
    c.phone AS customer_phone,
    v.id AS visit_id,
    v.appliance_problem,
    v.landmark,
    a.appointment_date,
    a.slot,
    a.status AS appointment_status
FROM appointment_schedules AS a
JOIN technicians AS t
    ON a.technician_id = t.id
JOIN visits AS v
    ON a.visit_id = v.id
JOIN customers AS c
    ON v.customer_id = c.id
WHERE
    a.appointment_date = CURRENT_DATE + 1
    AND a.status = 'SCHEDULED'
ORDER BY
    t.name,
    a.slot;
```

**Purpose:** Retrieves the next day's technician-wise appointment schedule.

### 1.5 Preventing Double Booking

The application checks technician availability before assigning an appointment.

The database also enforces a unique constraint on:

- Technician ID
- Appointment date
- Appointment slot

If two requests attempt to book the same slot concurrently, PostgreSQL rejects the conflicting insert.

This provides database-level protection against duplicate technician-slot bookings.

---

## 2. MongoDB Database

MongoDB is used to store unstructured and semi-structured information generated during AI agent execution.

The application uses PyMongo for database operations.

Database name: `shramii`

### 2.1 MongoDB Collections

| Collection | Purpose |
|---|---|
| call_transcripts | Stores customer-agent conversations. |
| extracted_details | Stores structured repair information extracted by the Detail Agent. |
| agent_decisions | Stores agent decisions, next actions, RAG results and human handoff information. |

### 2.2 Sample Call Transcript Document

Collection: `call_transcripts`

```json
{
  "customer_id": "C101",
  "visit_id": "V101",
  "call_status": "ANSWERED",
  "transcript": [
    {
      "speaker": "CUSTOMER",
      "message": "My refrigerator is not cooling."
    },
    {
      "speaker": "AGENT",
      "message": "Please provide your nearby landmark and preferred visit time."
    }
  ],
  "created_at": "2026-12-30T08:00:00Z"
}
```

### 2.3 Sample Extracted Details Document

Collection: `extracted_details`

```json
{
  "customer_id": "C101",
  "visit_id": "V101",
  "appliance_problem": "Refrigerator is not cooling",
  "landmark": "Near City Mall",
  "preferred_time": "Tomorrow morning",
  "language": "English",
  "urgent": false,
  "unclear_details": false,
  "created_at": "2026-12-30T08:00:00Z"
}
```

### 2.4 Sample Agent Decision Document

Collection: `agent_decisions`

```json
{
  "customer_id": "C101",
  "visit_id": "V101",
  "intent": "UNKNOWN_QUESTION",
  "next_action": "HUMAN_HANDOFF",
  "decision_reason": "No relevant information was found in the knowledge base.",
  "human_handoff": true,
  "customer_question": "What is quantum physics?",
  "rag_answer": null,
  "rag_answerable": false,
  "rag_reason": "No relevant information was found in the knowledge base.",
  "created_at": "2026-12-30T08:00:00Z"
}
```
### 2.5 MongoDB Query – Find Human Handoffs

The following query retrieves agent decisions that require human intervention.

```javascript
db.agent_decisions.find({
    human_handoff: true
}).sort({
    created_at: -1
}).limit(10);
```

This query is also implemented in the application through the `find_human_handoffs()` repository function.

### 2.6 MongoDB Connection Management

The application uses a cached MongoDB client to avoid creating unnecessary connections.

- Connection details are stored in environment variables.
- `get_mongo_client()` creates a reusable client.
- `get_database()` selects the Shramii database.
- `get_collection()` provides access to individual collections.
- `close_mongo_connection()` closes the client when required.

MongoDB stores conversation history, extracted information and AI decisions, while PostgreSQL maintains structured operational and scheduling records.

---

## 3. Database Responsibility Summary

| PostgreSQL | MongoDB |
|---|---|
| Customer records | Call transcripts |
| Technician records | Extracted repair details |
| Repair visits | Agent decisions |
| Waiting list | RAG question and answer records |
| Customer call responses | Human handoff records |
| Appointment schedules | AI execution history |
