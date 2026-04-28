"""HTTP routes: /ask, /health, /schema."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from chatbot.agent import build_agent
from chatbot.config import load_chatbot_config
from chatbot.retrievers.schema_retriever import describe_schema
from chatbot.tools.sql_tool import build_executor
from pipeline.load import make_engine
from pipeline.settings import load_settings

STATIC_DIR = Path(__file__).parent / "static"


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


class AskResponse(BaseModel):
    answer: str
    sql: str | None = None
    rows: str | None = None
    error: str | None = None


@lru_cache(maxsize=1)
def _agent():
    return build_agent()


@lru_cache(maxsize=1)
def _executor():
    settings = load_settings()
    if settings.db is None:
        raise RuntimeError("DB not configured")
    cfg = load_chatbot_config()
    return build_executor(make_engine(settings.db), cfg.get("guardrails", {}))


def register_routes(app: FastAPI) -> None:
    @app.get("/", include_in_schema=False)
    def root() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/schema")
    def schema() -> dict[str, str]:
        ex = _executor()
        return {"schema": describe_schema(ex.engine, ex.allowed_tables)}

    @app.post("/ask", response_model=AskResponse)
    def ask(req: AskRequest) -> AskResponse:
        try:
            resp = _agent().ask(req.question)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=500, detail=str(exc)) from exc
        return AskResponse(
            answer=resp.answer or "",
            sql=resp.sql,
            rows=resp.rows_text,
            error=resp.error,
        )
