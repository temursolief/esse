from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db import Essay, EssayScore, Feedback, get_session, init_db
from app.models import EssayAnalysis, EssayRequest, HistoryItem
from app.services.retrieval import load_seed_data
from app.services.scorer import analyze_essay
from app.services.vector_store import seed_qdrant


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await seed_qdrant()
    yield


settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@app.get("/api/samples")
async def samples() -> dict:
    data = load_seed_data()
    return {"sample_essays": data["sample_essays"], "references": data["references"]}


@app.post("/api/analyze", response_model=EssayAnalysis)
async def analyze(payload: EssayRequest, session: AsyncSession = Depends(get_session)) -> EssayAnalysis:
    result = await analyze_essay(payload)

    essay_record = Essay(task_type=payload.task_type, prompt=payload.prompt, essay=payload.essay)
    session.add(essay_record)
    await session.flush()

    score = EssayScore(
        essay_id=essay_record.id,
        tr=result.scores.TR,
        cc=result.scores.CC,
        lr=result.scores.LR,
        gra=result.scores.GRA,
        overall=result.scores.overall,
    )
    session.add(score)
    for category, feedback in result.feedback.items():
        body = feedback.model_dump_json()
        session.add(Feedback(essay_id=essay_record.id, category=category, body=body))
    await session.commit()

    result.id = essay_record.id
    return result


@app.get("/api/history", response_model=list[HistoryItem])
async def history(session: AsyncSession = Depends(get_session)) -> list[HistoryItem]:
    statement = (
        select(Essay, EssayScore)
        .join(EssayScore, EssayScore.essay_id == Essay.id)
        .order_by(Essay.created_at.desc())
        .limit(50)
    )
    rows = (await session.execute(statement)).all()
    return [
        HistoryItem(
            id=essay.id,
            task_type=essay.task_type,
            prompt=essay.prompt,
            essay_preview=essay.essay[:180],
            overall=score.overall,
            created_at=essay.created_at.isoformat(),
        )
        for essay, score in rows
    ]
