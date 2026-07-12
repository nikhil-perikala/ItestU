# ItestU

A production-grade, multi-agent automation testing platform. A user brings their
own web/mobile application; a 4-agent pipeline (Explorer, Generator, Executor,
Validator) understands it, generates test cases, executes them at scale, and
produces a downloadable bug report where every bug ships with an AI-suggested
fix. Every agent's output pauses for human review before the next agent runs.

## Architecture

- **Orchestration**: LangGraph (`app/orchestrator/`) — a `StateGraph` of the
  four agents plus two human-approval gate nodes ("understanding" after the
  Explorer, "suite" after the Generator). Gates are LangGraph dynamic
  `interrupt()` calls backed by `AsyncPostgresSaver`, so a paused run's full
  state survives a process crash/restart, not just a database mirror of it.
- **Backend**: FastAPI (`app/main.py`, `app/api/routes/`) — projects, runs,
  approvals, and export endpoints (export rendering itself arrives in
  Milestone 4).
- **State stores**: Postgres + pgvector (schema in `alembic/versions/`) is the
  system of record; the LangGraph checkpointer owns the full per-run state,
  the `runs` table is a thin, queryable mirror of it. Redis is provisioned
  for the job queue / pub-progress channel used starting Milestone 3.
- **Agents** (`app/agents/`): Milestone 1 ships all four as stubs that write
  small, real, traceable fake data (a fake Application Model, a fake test
  suite, fake run results, one fake triaged bug) so the graph, checkpoints,
  and API are exercised end-to-end. Real crawling/generation/execution/
  triage logic lands in Milestones 2–4.

## Prerequisites

- Docker Desktop
- Python 3.13 (a `py -3.13` launcher install works; the venv here is built on it)

## Quickstart

```bash
# 1. Bring up Postgres (pgvector) and Redis
docker compose up -d

# 2. Create and activate a Python 3.13 venv, install deps
py -3.13 -m venv .venv
./.venv/Scripts/pip install -r requirements.txt

# 3. Copy env and adjust if needed
cp .env.example .env

# 4. Apply the full schema
./.venv/Scripts/python -m alembic upgrade head

# 5. Run the unit tests (graph pauses, rejection-feedback loop, auto_approve,
#    checkpoint survival across a fresh checkpointer connection)
./.venv/Scripts/python -m pytest tests/ -v

# 6. Start the API (must be launched this way, not `uvicorn app.main:app`  —
#    see the comment in app/main.py's __main__ block for why, on Windows)
./.venv/Scripts/python -m app.main
```

> Note: if port 5432 is already in use on your machine by something outside
> this project, `docker-compose.yml` publishes Postgres on host port **5433**
> instead (see the note in `.env.example`).

## Demo: a run that pauses at both checkpoints and survives a restart

With the server running from step 6 above, in another terminal:

```bash
# Create a project
curl -s -X POST http://127.0.0.1:8000/projects \
  -H "Content-Type: application/json" -d '{"name":"Demo App"}'
# -> note the "id" as PROJECT_ID

# Create a run (auto_approve=false so it pauses for human review)
curl -s -X POST http://127.0.0.1:8000/projects/$PROJECT_ID/runs \
  -H "Content-Type: application/json" -d '{"auto_approve": false}'
# -> note the "id" as RUN_ID

# Start it — Explorer runs, then pauses at the "understanding" checkpoint
curl -s -X POST http://127.0.0.1:8000/runs/$RUN_ID/start
# workflow_status: "paused", pending_checkpoint: "understanding"

# --- kill the server process here (Ctrl+C or `kill <pid>`) ---
# --- start it again: ./.venv/Scripts/python -m app.main ---

# Prove the paused checkpoint survived the restart (reconnects to the
# Postgres checkpointer, not just the DB mirror)
curl -s -X POST http://127.0.0.1:8000/runs/$RUN_ID/resume
# still: workflow_status: "paused", pending_checkpoint: "understanding"

# Approve the understanding checkpoint -> Generator runs, pauses at "suite"
curl -s -X POST http://127.0.0.1:8000/runs/$RUN_ID/approvals \
  -H "Content-Type: application/json" \
  -d '{"step_name":"understanding","status":"approved","payload":{}}'
# workflow_status: "paused", pending_checkpoint: "suite"

# Approve the suite checkpoint -> Executor + Validator run to completion
curl -s -X POST http://127.0.0.1:8000/runs/$RUN_ID/approvals \
  -H "Content-Type: application/json" \
  -d '{"step_name":"suite","status":"approved","payload":{}}'
# workflow_status: "completed"
```

Rejecting a checkpoint instead of approving it (`"status":"rejected"`, with a
`"payload"` of reviewer feedback) routes back into the same agent, which
receives that feedback as input and re-runs before pausing again — see
`app/agents/explorer.py` / `generator.py` and `tests/test_workflow.py::test_rejection_feedback_passed_to_reinvoked_node`.

## Repository layout

See `itestu_master_build_prompt_v2.md` Section 5 for the canonical structure;
the repo mirrors it exactly.

## Status

**Milestone 1 (skeleton) complete.** Full schema, LangGraph orchestrator with
4 stub agents and both human interrupts on a Postgres checkpointer, FastAPI
create/run/resume/approve endpoints, docker-compose for Postgres+pgvector and
Redis. Milestone 2 (real Explorer agent, web-only) is next.
