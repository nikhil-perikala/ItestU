from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import approvals, exports, projects, runs
from app.orchestrator.checkpointer import get_checkpointer, setup_checkpointer
from app.orchestrator.graph import build_graph


@asynccontextmanager
async def lifespan(app: FastAPI):
    await setup_checkpointer()
    async with get_checkpointer() as checkpointer:
        app.state.graph = build_graph(checkpointer)
        yield


app = FastAPI(title="ItestU", lifespan=lifespan)

app.include_router(projects.router)
app.include_router(runs.router)
app.include_router(approvals.router)
app.include_router(exports.router)


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    # Run via `python -m app.main`, not `python -m uvicorn app.main:app`: the
    # uvicorn CLI creates its event loop (Proactor, on Windows) before it
    # imports the app module, so app.config's loop-policy fix would run too
    # late. Importing this module fully (setting the policy) before calling
    # uvicorn.run() here keeps the ordering correct.
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
