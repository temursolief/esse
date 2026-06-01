from typing import Literal

from pydantic import BaseModel, Field


TaskType = Literal["Task 1 Academic", "Task 1 GT", "Task 2"]


class EssayRequest(BaseModel):
    essay: str = Field(min_length=80, max_length=12000)
    prompt: str = Field(min_length=10, max_length=3000)
    task_type: TaskType


class CriterionScores(BaseModel):
    TR: float
    CC: float
    LR: float
    GRA: float
    overall: float


class ErrorAnnotation(BaseModel):
    sentence: str
    start: int | None = None
    end: int | None = None
    error: str
    explanation: str
    suggestion: str
    severity: Literal["low", "medium", "high"] = "medium"


class CriterionFeedback(BaseModel):
    strengths: list[str]
    weaknesses: list[str]
    how_to_improve: list[str]


class VocabularyAnalysis(BaseModel):
    range_level: str
    strong_words: list[str]
    overused_words: list[str]
    collocation_notes: list[str]
    upgrade_suggestions: list[str]


class GrammarAnalysis(BaseModel):
    accuracy_level: str
    complex_structures: list[str]
    recurring_errors: list[str]
    punctuation_notes: list[str]


class Recommendation(BaseModel):
    title: str
    action: str
    priority: Literal["high", "medium", "low"]


class RetrievedReference(BaseModel):
    title: str
    source: str
    text: str
    score: float


class EssayAnalysis(BaseModel):
    id: int | None = None
    scores: CriterionScores
    feedback: dict[str, CriterionFeedback]
    annotations: list[ErrorAnnotation]
    improved_version: str
    vocabulary: VocabularyAnalysis
    grammar: GrammarAnalysis
    recommendations: list[Recommendation]
    comparisons: list[RetrievedReference]
    response_time_ms: int
    model_used: str
    is_fallback: bool


class HistoryItem(BaseModel):
    id: int
    task_type: str
    prompt: str
    essay_preview: str
    overall: float
    created_at: str
