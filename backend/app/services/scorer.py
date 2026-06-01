import asyncio
import json
import re
import time

from openai import AsyncOpenAI
from pydantic import ValidationError

from app.core.config import get_settings
from app.models import (
    CriterionFeedback,
    CriterionScores,
    ErrorAnnotation,
    EssayAnalysis,
    EssayRequest,
    GrammarAnalysis,
    Recommendation,
    RetrievedReference,
    VocabularyAnalysis,
)
from app.services.retrieval import retrieve_references, tokenize

SENTENCE_RE = re.compile(r"[^.!?]+[.!?]?")


def round_half(value: float) -> float:
    return round(value * 2) / 2


def split_sentences(text: str) -> list[str]:
    return [sentence.strip() for sentence in SENTENCE_RE.findall(text) if sentence.strip()]


def word_count(text: str) -> int:
    return len(tokenize(text))


def lexical_diversity(words: list[str]) -> float:
    return len(set(words)) / max(len(words), 1)


def estimate_scores(payload: EssayRequest) -> CriterionScores:
    words = tokenize(payload.essay)
    sentences = split_sentences(payload.essay)
    paragraphs = [p for p in payload.essay.split("\n") if p.strip()]
    count = len(words)
    diversity = lexical_diversity(words)
    avg_sentence = count / max(len(sentences), 1)
    target = 250 if payload.task_type == "Task 2" else 150

    length_score = 5.0 + min(max((count - target * 0.55) / (target * 0.45), 0), 1.5)
    paragraph_bonus = 0.8 if len(paragraphs) >= 3 else 0.2 if len(paragraphs) == 2 else -0.2
    prompt_terms = set(tokenize(payload.prompt))
    coverage = len(prompt_terms.intersection(set(words))) / max(len(prompt_terms), 1)

    tr = min(9, length_score + paragraph_bonus + coverage * 1.2)
    cc = min(9, 5.2 + paragraph_bonus + min(len(sentences) / 10, 1.0))
    lr = min(9, 5.0 + diversity * 3.2 + (0.5 if count > target else 0))
    gra = min(9, 5.3 + (0.8 if 12 <= avg_sentence <= 28 else 0.1) + min(len(sentences) / 14, 0.8))

    scores = [round_half(max(1, score)) for score in [tr, cc, lr, gra]]
    overall = round_half(sum(scores) / 4)
    return CriterionScores(TR=scores[0], CC=scores[1], LR=scores[2], GRA=scores[3], overall=overall)


async def openai_json(system: str, user: str) -> dict | list | None:
    settings = get_settings()
    if not settings.openai_api_key:
        return None

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    response = await client.chat.completions.create(
        model=settings.openai_model,
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    content = response.choices[0].message.content or "{}"
    return json.loads(content)


async def score_agent(payload: EssayRequest, references: list[RetrievedReference]) -> CriterionScores:
    reference_text = "\n".join(f"- {ref.title}: {ref.text}" for ref in references)
    system = "You are a careful IELTS writing examiner. Return JSON only."
    user = f"""
Evaluate this IELTS {payload.task_type} response using retrieved criteria.

Retrieved context:
{reference_text}

Prompt:
{payload.prompt}

Essay:
{payload.essay}

Return exactly:
{{"TR": number, "CC": number, "LR": number, "GRA": number, "overall": number}}
"""
    try:
        result = await openai_json(system, user)
        if isinstance(result, dict):
            return CriterionScores.model_validate(result)
    except (ValidationError, json.JSONDecodeError, Exception):
        pass
    return estimate_scores(payload)


async def annotation_agent(payload: EssayRequest) -> list[ErrorAnnotation]:
    annotations: list[ErrorAnnotation] = []
    for sentence in split_sentences(payload.essay):
        lowered = sentence.lower()
        start = payload.essay.find(sentence)
        if "government have" in lowered:
            annotations.append(ErrorAnnotation(sentence=sentence, start=start, end=start + len(sentence), error="subject-verb agreement", explanation="In formal IELTS writing, 'government' is usually treated as singular.", suggestion="Use 'the government has'.", severity="medium"))
        if "more better" in lowered:
            annotations.append(ErrorAnnotation(sentence=sentence, start=start, end=start + len(sentence), error="double comparative", explanation="English uses either 'better' or 'more effective', not both together.", suggestion="Use 'better' or 'more effective'.", severity="high"))
        if lowered.count(",") >= 4:
            annotations.append(ErrorAnnotation(sentence=sentence, start=start, end=start + len(sentence), error="sentence control", explanation="This sentence carries several clauses and may be difficult to control accurately.", suggestion="Split it into two clearer sentences.", severity="low"))
    if not annotations and len(split_sentences(payload.essay)) > 0:
        first = split_sentences(payload.essay)[0]
        annotations.append(ErrorAnnotation(sentence=first, start=payload.essay.find(first), end=payload.essay.find(first) + len(first), error="development", explanation="The main idea is understandable, but it would score higher with a more specific example.", suggestion="Add a concrete example connected to the prompt.", severity="low"))
    await asyncio.sleep(0)
    return annotations[:6]


async def vocabulary_agent(payload: EssayRequest) -> VocabularyAnalysis:
    words = tokenize(payload.essay)
    counts: dict[str, int] = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    overused = [word for word, count in sorted(counts.items(), key=lambda item: item[1], reverse=True) if count >= 4 and len(word) > 4][:6]
    strong = [word for word in sorted(set(words), key=len, reverse=True) if len(word) >= 9][:8]
    diversity = lexical_diversity(words)
    level = "flexible" if diversity > 0.58 else "adequate" if diversity > 0.45 else "limited"
    await asyncio.sleep(0)
    return VocabularyAnalysis(
        range_level=level,
        strong_words=strong,
        overused_words=overused,
        collocation_notes=[
            "Check noun-verb pairs around the main topic; IELTS rewards natural collocation more than rare words.",
            "Prefer precise topic words over repeated general words such as people, thing, and good.",
        ],
        upgrade_suggestions=[
            "Replace broad claims with topic-specific phrases from the question.",
            "Use fewer memorized linking phrases and more accurate referencing.",
        ],
    )


async def grammar_agent(payload: EssayRequest) -> GrammarAnalysis:
    sentences = split_sentences(payload.essay)
    complex_markers = ["although", "whereas", "while", "because", "which", "that", "if"]
    structures = [marker for marker in complex_markers if re.search(rf"\b{marker}\b", payload.essay, re.I)]
    recurring = []
    if re.search(r"\b(government|team|company) have\b", payload.essay, re.I):
        recurring.append("subject-verb agreement with collective nouns")
    if any(len(tokenize(sentence)) > 34 for sentence in sentences):
        recurring.append("long sentences with too many clauses")
    if not recurring:
        recurring.append("minor local accuracy issues; no severe repeated pattern detected")
    await asyncio.sleep(0)
    return GrammarAnalysis(
        accuracy_level="controlled" if len(recurring) == 1 else "developing",
        complex_structures=structures[:6] or ["Add more controlled subordinate clauses to show range."],
        recurring_errors=recurring,
        punctuation_notes=["Use commas to clarify clause boundaries, but avoid comma-heavy sentences."],
    )


async def feedback_agent(scores: CriterionScores, payload: EssayRequest, references: list[RetrievedReference]) -> dict[str, CriterionFeedback]:
    below = "more extension and support" if scores.TR < 7 else "more precision under timed conditions"
    await asyncio.sleep(0)
    return {
        "Task Response" if payload.task_type == "Task 2" else "Task Achievement": CriterionFeedback(
            strengths=["The response engages with the prompt and gives a recognizable position or purpose."],
            weaknesses=[f"The main limitation is {below}."],
            how_to_improve=["Make each body paragraph prove one clear claim with a specific example or data detail."],
        ),
        "Coherence & Cohesion": CriterionFeedback(
            strengths=["Ideas are understandable and can be followed in sequence."],
            weaknesses=["Some transitions may rely on surface linking rather than clear logical progression."],
            how_to_improve=["Start each paragraph with a controlling idea, then use referencing words to connect back naturally."],
        ),
        "Lexical Resource": CriterionFeedback(
            strengths=["Vocabulary is sufficient for communicating the main argument."],
            weaknesses=["Some wording is general and could be more topic-specific."],
            how_to_improve=["Build a small bank of collocations for this topic and use them only where they fit naturally."],
        ),
        "Grammar Range & Accuracy": CriterionFeedback(
            strengths=["The essay contains mostly understandable sentence forms."],
            weaknesses=["Accuracy and sentence control are the main ceiling if complex sentences become overloaded."],
            how_to_improve=["Use one complex idea per sentence, then edit for verb agreement, articles, and punctuation."],
        ),
    }


async def improvement_agent(payload: EssayRequest) -> str:
    paragraphs = [p.strip() for p in payload.essay.split("\n") if p.strip()]
    if not paragraphs:
        return payload.essay
    improved = []
    for paragraph in paragraphs:
        paragraph = re.sub(r"\bgovernment have\b", "government has", paragraph, flags=re.I)
        paragraph = re.sub(r"\bmore better\b", "better", paragraph, flags=re.I)
        improved.append(paragraph)
    await asyncio.sleep(0)
    return "\n\n".join(improved)


async def recommendation_agent(scores: CriterionScores, payload: EssayRequest) -> list[Recommendation]:
    recs = [
        Recommendation(title="Add evidence", action="Write one sentence after every main claim that gives an example, result, or reason.", priority="high"),
        Recommendation(title="Tighten paragraph roles", action="Use a four-part paragraph habit: topic sentence, explanation, example, link to question.", priority="medium"),
        Recommendation(title="Edit for accuracy", action="Spend the final three minutes checking verbs, articles, plural nouns, and punctuation.", priority="medium"),
    ]
    if scores.LR < 7:
        recs.insert(1, Recommendation(title="Build topic vocabulary", action="Create ten natural collocations for the prompt topic and practice using five of them in full sentences.", priority="high"))
    await asyncio.sleep(0)
    return recs[:5]


async def analyze_essay(payload: EssayRequest) -> EssayAnalysis:
    started = time.perf_counter()
    references = await retrieve_references(payload.essay, payload.prompt, payload.task_type)
    scores = await score_agent(payload, references)

    annotations, vocabulary, grammar, feedback, improved, recommendations = await asyncio.gather(
        annotation_agent(payload),
        vocabulary_agent(payload),
        grammar_agent(payload),
        feedback_agent(scores, payload, references),
        improvement_agent(payload),
        recommendation_agent(scores, payload),
    )

    elapsed = int((time.perf_counter() - started) * 1000)
    settings = get_settings()
    return EssayAnalysis(
        scores=scores,
        feedback=feedback,
        annotations=annotations,
        improved_version=improved,
        vocabulary=vocabulary,
        grammar=grammar,
        recommendations=recommendations,
        comparisons=references[:3],
        response_time_ms=elapsed,
        model_used=settings.openai_model if settings.openai_api_key else "local-fallback",
        is_fallback=not bool(settings.openai_api_key),
    )
