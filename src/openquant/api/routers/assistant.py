"""Assistant endpoint: RAG + tool-calling research assistant."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from openquant.api.auth import get_current_user
from openquant.api.observability import assistant_queries_total
from openquant.assistant.assistant import answer_question
from openquant.shared.logging import get_logger

router = APIRouter(prefix="/assistant", tags=["assistant"])
log = get_logger(__name__)


class AssistantQuery(BaseModel):
    question: str


@router.post("/query")
async def query(body: AssistantQuery, user: dict = Depends(get_current_user)) -> dict:
    if not body.question.strip():
        raise HTTPException(status_code=400, detail="question is required")
    try:
        result = answer_question(body.question)
        assistant_queries_total.labels(status="success").inc()
        return result
    except Exception as exc:
        log.error("assistant_failed", error=str(exc))
        assistant_queries_total.labels(status="error").inc()
        raise HTTPException(status_code=503, detail=f"Assistant unavailable: {exc}") from exc
