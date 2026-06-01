from collections.abc import AsyncIterator
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), default="Demo Student")
    email: Mapped[str] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Essay(Base):
    __tablename__ = "essays"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True)
    task_type: Mapped[str] = mapped_column(String(40), index=True)
    prompt: Mapped[str] = mapped_column(Text)
    essay: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)

    score: Mapped["EssayScore"] = relationship(back_populates="essay_record", cascade="all, delete-orphan")
    feedback: Mapped[list["Feedback"]] = relationship(back_populates="essay_record", cascade="all, delete-orphan")


class EssayScore(Base):
    __tablename__ = "essay_scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    essay_id: Mapped[int] = mapped_column(ForeignKey("essays.id"))
    tr: Mapped[float] = mapped_column(Float)
    cc: Mapped[float] = mapped_column(Float)
    lr: Mapped[float] = mapped_column(Float)
    gra: Mapped[float] = mapped_column(Float)
    overall: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    essay_record: Mapped[Essay] = relationship(back_populates="score")


class Feedback(Base):
    __tablename__ = "feedback"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    essay_id: Mapped[int] = mapped_column(ForeignKey("essays.id"))
    category: Mapped[str] = mapped_column(String(80))
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    essay_record: Mapped[Essay] = relationship(back_populates="feedback")


class SampleEssay(Base):
    __tablename__ = "sample_essays"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_type: Mapped[str] = mapped_column(String(40), index=True)
    prompt: Mapped[str] = mapped_column(Text)
    essay: Mapped[str] = mapped_column(Text)
    band: Mapped[float] = mapped_column(Float)
    tr: Mapped[float] = mapped_column(Float)
    cc: Mapped[float] = mapped_column(Float)
    lr: Mapped[float] = mapped_column(Float)
    gra: Mapped[float] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(255))


class FeedbackTemplate(Base):
    __tablename__ = "feedback_templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mistake_type: Mapped[str] = mapped_column(String(120), index=True)
    feedback: Mapped[str] = mapped_column(Text)


settings = get_settings()
engine = create_async_engine(settings.database_url, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with AsyncSessionLocal() as session:
        yield session
