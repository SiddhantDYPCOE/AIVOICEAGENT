# Shramii Voice AI Agent

A text-based Voice AI Agent prototype for a home-appliance repair service. It simulates customer call responses, collects repair details, checks technician availability, handles rescheduling, and routes urgent or unclear cases to a human.

> **Scope:** This assignment prototype uses mock customer and appointment data. It provides a text simulation; it does not place real telephone calls.

## Features

- **Calling Agent:** Handles confirm, cancel, reschedule, invalid input, no answer, and do-not-call responses.
- **Detail Agent:** Extracts appliance problem, landmark, preferred time, language, urgency, and unclear details into structured output. Supports English, Hindi, and Marathi.
- **Scheduling and Booking Agents:** Check technician slots, offer alternatives, confirm rescheduling, and allocate freed slots to waiting-list customers.
- **Decision Agent:** Selects the next action and records a reason, including human handoff for urgent or unclear cases.
- **RAG:** Answers customer questions using the local repair FAQ and price knowledge base. Unsupported questions are routed to human review.
- **Persistence:** Uses PostgreSQL for structured operational data and MongoDB for transcripts, extracted details, and agent decisions.
- **Workflow:** LangGraph connects the agents with conditional routing and pause/resume confirmation.
- **Tracing:** LangSmith can capture workflow traces when configured.

## LangGraph Workflow

The following diagram is generated directly from the compiled LangGraph workflow using `graph.get_graph().draw_mermaid_png()`.

![Shramii Voice AI Agent LangGraph Workflow](workflow_diagram.png)

## Technology

- Python
- LangGraph and LangChain
- Groq-hosted chat model
- SQLAlchemy and PostgreSQL
- PyMongo and MongoDB
- Pydantic
- pytest

## Project structure

~~~text
.
├── app/
│   ├── agents/                 # Calling, detail, scheduling, booking, decision, RAG and persistence agents
│   ├── core/                   # LLM configuration
│   ├── database/               # SQLAlchemy models, PostgreSQL and MongoDB repositories
│   ├── graph/                  # Shared state and LangGraph workflow
│   └── rag/                    # FAQ knowledge base, retrieval and question-answering
├── docs/
│   └── database_design.md      # PostgreSQL and MongoDB design
├── samples/
│   ├── training_data.jsonl     # 10 structured language examples
│   └── evaluate_training_data.py
├── tests/                      # Automated unit and end-to-end workflow tests
├── workflow_diagram.png        # Generated LangGraph workflow diagram
├── pytest.ini
└── requirements.txt
~~~

## Prerequisites

- Python 3.13
- PostgreSQL database
- MongoDB database (local or hosted)
- Groq API key
- Optional: LangSmith account and API key for tracing

## Setup

### 1. Clone the repository

~~~bash
git clone https://github.com/SiddhantDYPCOE/AIVOICEAGENT.git
cd AIVOICEAGENT
~~~

### 2. Create and activate a virtual environment

Windows PowerShell:

~~~powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
~~~

macOS/Linux:

~~~bash
python3 -m venv venv
source venv/bin/activate
~~~

### 3. Install dependencies

~~~bash
python -m pip install --upgrade pip
pip install -r requirements.txt
~~~

### 4. Configure environment variables

Create a .env file in the project root. Add your own credentials; do not commit this file.

~~~env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile

DATABASE_URL=postgresql://username:password@localhost:5432/shramii

MONGODB_URI=mongodb://localhost:27017/
MONGODB_DATABASE=shramii

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=shramii-voice-agent
~~~

Use the connection strings for your own PostgreSQL and MongoDB instances. GROQ_MODEL and MONGODB_DATABASE have defaults in the application. LangSmith variables are only needed when tracing is desired.

### 5. Create PostgreSQL tables

After configuring DATABASE_URL, run:

~~~bash
python -c "from app.database.postgres import Base, engine; from app.database import models; Base.metadata.create_all(bind=engine); print('PostgreSQL tables created')"
~~~

### 6. Seed mock data

~~~bash
python -m app.database.seed
~~~

The seed script inserts mock customers, technicians, repair visits, waiting-list entries, and appointment assignments. It uses the sample date configured in app/database/seed.py; adjust TOMORROW there when running the demo on a different date.

## Run tests

Run the complete automated test suite:

~~~bash
python -m pytest -v
~~~

Run with statement coverage:

~~~bash
python -m pytest --cov=app --cov-report=term-missing
~~~

The current development run completed **73 tests successfully**. Coverage depends on the exact code and test run; generate a fresh report rather than treating this number as permanent.

## Evaluate the JSONL examples

The repository contains 10 examples in samples/training_data.jsonl. They are loaded as few-shot prompt examples by the Detail Agent; model fine-tuning is not performed.

Run the evaluator (requires configured LLM credentials):

~~~bash
python -m samples.evaluate_training_data
~~~

The evaluator compares the Detail Agent's extracted fields against the expected fields in each example. Since LLM responses can vary, review any mismatches.

## Databases

- **PostgreSQL** stores customers, technicians, visits, waiting-list entries, call responses, and appointment schedules. Relational constraints protect technician/date/slot uniqueness.
- **MongoDB** stores call transcripts, extracted details, and agent decision records, which are semi-structured and useful for reviewing AI interactions.

See [Database Design](docs/database_design.md) for the schema responsibilities, constraints, and example queries.

## LangSmith traces

When LangSmith environment variables are configured, workflow runs can be traced in the configured LangSmith project. The following three publicly shared links demonstrate the complete workflow and specific execution scenarios:

1. **Complete rescheduling workflow:** [View public trace](https://aws.smith.langchain.com/public/5ac8b3ba-68c8-410e-a854-d65fbf65189e/t)
2. **Additional full workflow example:** [View public workflow](https://aws.smith.langchain.com/public/48511b50-cb0e-438e-b97e-b361fd45920a/t)
3. **Keyboard interrupt / pause-and-resume workflow:** [View public trace](https://aws.smith.langchain.com/public/397cab05-ef09-4cdb-b176-db38426aba74/r/01a2c4f9-20f7-7163-ac3c-0796da089ce8?start_time=2026-12-30T03%3A23%3A10.96703Z)
4. **Unclear customer confirmation / human handoff:** [View public trace](https://aws.smith.langchain.com/public/a9c16473-8b89-41bd-af26-4e37d6002af2/r/01a2c4f6-6abc-761f-8ca3-3e902e27b0e7?start_time=2026-12-30T03%3A20%3A13.244907Z)

These links are shared publicly. Review trace contents for sensitive information before distributing them. Do not publish API keys or private customer information.

## Limitations

- Calls are simulated through text input; no telephony provider is integrated.
- The prototype uses mock customer and visit records.
- The compiled graph uses an in-memory checkpointer for pause/resume during the running process. It is not a production durable checkpoint store.
- The sample seed date is configured in the seed script and must be updated for a later demo date.
