# Production-Grade FastAPI LangGraph Agent Backend

Building AI agents that work locally in a notebook is simple. Building AI agents that can scale in a production environment is incredibly hard. 

Most templates stop at the demo phase. When you move to production, you immediately hit real-world engineering challenges: managing stateful multi-turn conversations, persisting long-term memory across sessions, gracefully handling LLM provider failures, enforcing security via authentication and rate-limiting, and gaining visibility into what your agent is actually doing.

This repository provides a battle-tested, high-performance backend architecture built on **FastAPI** and **LangGraph** designed to solve these exact problems. It is designed to be a robust foundation that handles all the heavy lifting, allowing you to focus purely on your agent's unique business logic.

---

## System Architecture

The backend implements a decoupled, highly observable, and resilient architecture:

```mermaid
graph TD
    Client[Client App] -->|HTTPS / SSE| API[FastAPI Web Server]
    API -->|Auth / Rate Limiting| Middleware[SlowAPI + JWT Auth]
    Middleware -->|Agent Execution| Graph[LangGraph Stateful Agent]
    Graph -->|Persistent State| PG[PostgreSQL Checkpointer]
    Graph -->|Long-Term Memory| Mem0[Mem0 + pgvector]
    Graph -->|Search / Tools| Tools[Agent Tools]
    Graph -->|LLM Calls| Registry[LLM Registry / Fallback]
    Registry -->|Telemetry| Langfuse[Langfuse Tracing]
    API -->|Metrics| Prometheus[Prometheus Metrics]
    Prometheus -->|Visualizations| Grafana[Grafana Dashboard]
    API -->|Caching| Redis[Redis / Valkey Cache]
```

- **Stateful Orchestration**: LangGraph acts as the state machine, running our agent graph and persisting step-by-step execution checkpoints in PostgreSQL.
- **Resilient Inference**: The LLM Service implements circular model fallback and exponential backoff retries to guarantee uptime even during provider outages.
- **Semantic Memory**: Employs pgvector and Mem0 to store and retrieve memories, preferences, and facts about the user across multiple sessions.
- **Caching Layer**: Utilizes Valkey/Redis for database caching and rapid configuration retrieval.

---

## Tech Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **API Framework** | FastAPI | High-performance, asynchronous web framework with native OpenAPI specs. |
| **Agent Engine** | LangGraph | State machine framework for building cyclic, multi-agent workflows. |
| **Inference Service** | LangChain Core | Driver layer for managing LLM clients, tool bindings, and prompt templates. |
| **Database & State** | PostgreSQL + pgvector | Holds application tables, session checkpoints, and semantic vector embeddings. |
| **Caching / Memory** | Redis / Valkey | High-speed cache for session rate-limits and database response caching. |
| **Observability** | Langfuse | Open-source LLM engineering platform for traces, spans, and prompt management. |
| **Metrics Collector** | Prometheus | Collects system performance, latencies, and custom application metrics. |
| **Visualization** | Grafana | Dashboard visualization engine for graphing system health and metrics. |
| **Migrations** | Alembic | Lightweight database migration tool for SQLAlchemy/SQLModel schemas. |

---

## What's Included

- **Stateful Checkpointing**: Native LangGraph checkpointing backed by PostgreSQL to resume conversations and support human-in-the-loop flows.
- **Self-Hosted Long-Term Memory**: Mem0-driven memory extraction stored in your own pgvector database—no third-party cloud memory locks.
- **Failover-Safe Inference**: A dedicated LLM service with circular model rotation (rotating through backup models if primary fails) and bounded timeout budgets.
- **Production Guardrails**: JWT authentication with cryptographically signed session tokens and endpoint-specific rate limiting.
- **Structured Logging**: Contextual logging injecting `user_id`, `session_id`, and `request_id` into every log line automatically.
- **Automated Evaluations**: Offline evaluation harness comparing agent outputs against gold-standard test suites to catch regressions before they hit production.

---

## Quickstart

### Prerequisites
- Python 3.13+
- Docker & Docker Compose
- OpenAI API Key (or other configured providers)

### 1. Setup Environment
Clone the repository and copy the environment template:
```bash
git clone https://github.com/KevinAi18/fastapi-ai-agent-backend.git
cd fastapi-ai-agent-backend
cp .env.example .env.development
```
Edit `.env.development` and add your `OPENAI_API_KEY`.

### 2. Launch Services (Docker)
Start the PostgreSQL database, Redis cache, Prometheus metrics, Grafana dashboards, and the FastAPI backend:
```bash
docker-compose up -d
```
The API will be available at [http://localhost:8000](http://localhost:8000). Interactive documentation can be accessed at [http://localhost:8000/docs](http://localhost:8000/docs).

### 3. Run Locally (Without Docker)
If you prefer to run the application outside of Docker:
```bash
# Install dependencies
pip install uv
uv pip install -e .

# Run migrations
alembic upgrade head

# Start FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## API Endpoints

All endpoints are versioned and located under `/api/v1`.

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/register` | None | Register a new user and generate a JWT access token. |
| `POST` | `/auth/login` | None | Authenticate a user using email/password (form-encoded). |
| `POST` | `/auth/session` | Bearer | Initialize a new, authenticated chat session. |
| `GET` | `/auth/sessions` | Bearer | Retrieve all session IDs associated with the current user. |
| `PATCH`| `/auth/session/{id}/name`| Bearer | Update the name of a specific active session. |
| `DELETE`| `/auth/session/{id}` | Bearer | Remove a session and its associated chat history. |
| `POST` | `/chatbot/chat` | Bearer | Send a message to the agent and receive a completed response. |
| `POST` | `/chatbot/chat/stream` | Bearer | Stream agent responses in real-time using Server-Sent Events (SSE). |
| `GET` | `/chatbot/messages` | Bearer | Retrieve the message history for the active session. |
| `DELETE`| `/chatbot/messages` | Bearer | Clear the chat history for the active session. |

---

## Observability & Monitoring

The production stack utilizes three pillars of observability:

1. **Langfuse (LLM Tracing)**: Automatically captures detailed traces of prompt inputs, outputs, token costs, latency, and tool execution graphs. Toggle with `LANGFUSE_TRACING_ENABLED=true`.
2. **Prometheus (System Metrics)**: Exposes metrics at `/metrics` monitoring request durations, database connection pools, cache hits, LLM failures, and stream token rates.
3. **Grafana (Visualization)**: Pre-configured dashboards to track endpoint latency (p95, p99), active user sessions, token usage, error rates, and system resource load.

---

## Interview Q&A

### How do you handle LLM observability in production?

LLM observability in production requires a multi-layered approach that addresses different granularities of data:

1. **Request Tracing & Spans (Langfuse)**: We trace the execution graph of our LangGraph agent step-by-step. Each node traversal, tool execution, and LLM prompt/completion is captured as a span. This lets us pinpoint exactly where latency spikes occur, where prompt templates fail, and visualizes the exact execution path the agent took.
2. **System & Business Metrics (Prometheus + Grafana)**: We instrument our application using Prometheus client libraries to capture operational metrics—like request throughput, HTTP error rates, LLM response latencies (stream/non-stream), token usage, rate-limit triggers, and database pool utilization. These are plotted on Grafana dashboards for real-time alerting and capacity planning.
3. **Structured Context Logging (Structlog)**: We carry unique correlation IDs (request_id, session_id, user_id) down to the logs of every single background task and service call. If a failure happens, we can query our centralized logs and see the entire narrative of that specific request.
4. **Offline Evaluation (Evaluation Framework)**: Before pushing updates, we run automated evaluation pipelines comparing agent trajectories against gold-standard test cases to prevent regression in agent behaviors and tool usage.

---

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.
