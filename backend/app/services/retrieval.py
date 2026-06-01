import json
import math
import re
from functools import lru_cache
from pathlib import Path

from app.models import RetrievedReference

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z'-]+")
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "seed_data.json"


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


def term_vector(text: str) -> dict[str, float]:
    vector: dict[str, float] = {}
    for token in tokenize(text):
        if len(token) > 2:
            vector[token] = vector.get(token, 0.0) + 1.0
    return vector


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(weight * b.get(term, 0.0) for term, weight in a.items())
    norm_a = math.sqrt(sum(weight * weight for weight in a.values()))
    norm_b = math.sqrt(sum(weight * weight for weight in b.values()))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


@lru_cache
def load_seed_data() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


async def retrieve_references(essay: str, prompt: str, task_type: str, limit: int = 5) -> list[RetrievedReference]:
    from app.services.vector_store import search_qdrant

    qdrant_results = await search_qdrant(essay, prompt, task_type, limit)
    if qdrant_results:
        return qdrant_results

    data = load_seed_data()
    query = term_vector(f"{task_type} {prompt} {essay}")
    candidates = []

    for item in data["references"]:
        score = cosine(query, term_vector(f"{item['title']} {item['text']}"))
        candidates.append(RetrievedReference(title=item["title"], source=item["source"], text=item["text"], score=score))

    for item in data["sample_essays"]:
        score = cosine(query, term_vector(f"{item['task_type']} {item['prompt']} {item['essay']}"))
        text = f"Band {item['band']} sample: {item['essay']}"
        candidates.append(RetrievedReference(title=item["prompt"], source=item["source"], text=text, score=score))

    return sorted(candidates, key=lambda ref: ref.score, reverse=True)[:limit]
