from qdrant_client import AsyncQdrantClient
from qdrant_client.http.models import Distance, FieldCondition, Filter, MatchValue, PointStruct, VectorParams

from app.core.config import get_settings
from app.models import RetrievedReference
from app.services.retrieval import load_seed_data, term_vector

VECTOR_SIZE = 128


def embedding(text: str) -> list[float]:
    vector = [0.0] * VECTOR_SIZE
    for token, weight in term_vector(text).items():
        vector[hash(token) % VECTOR_SIZE] += weight
    norm = sum(value * value for value in vector) ** 0.5
    return [value / norm for value in vector] if norm else vector


def client() -> AsyncQdrantClient | None:
    settings = get_settings()
    if not settings.qdrant_url:
        return None
    return AsyncQdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key, timeout=1.5)


async def seed_qdrant() -> None:
    qdrant = client()
    if qdrant is None:
        return

    settings = get_settings()
    try:
        collections = await qdrant.get_collections()
        exists = any(item.name == settings.qdrant_collection for item in collections.collections)
        if not exists:
            await qdrant.create_collection(
                collection_name=settings.qdrant_collection,
                vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
            )

        data = load_seed_data()
        points: list[PointStruct] = []
        point_id = 1
        for item in data["references"]:
            text = f"{item['title']} {item['text']}"
            points.append(
                PointStruct(
                    id=point_id,
                    vector=embedding(text),
                    payload={**item, "kind": "reference", "task_type": "all"},
                )
            )
            point_id += 1
        for item in data["sample_essays"]:
            text = f"{item['task_type']} {item['prompt']} {item['essay']}"
            points.append(
                PointStruct(
                    id=point_id,
                    vector=embedding(text),
                    payload={
                        "title": item["prompt"],
                        "source": item["source"],
                        "text": f"Band {item['band']} sample: {item['essay']}",
                        "kind": "sample",
                        "task_type": item["task_type"],
                    },
                )
            )
            point_id += 1

        await qdrant.upsert(collection_name=settings.qdrant_collection, points=points)
    except Exception:
        return
    finally:
        await qdrant.close()


async def search_qdrant(essay: str, prompt: str, task_type: str, limit: int = 5) -> list[RetrievedReference]:
    qdrant = client()
    if qdrant is None:
        return []

    settings = get_settings()
    query_filter = Filter(
        should=[
            FieldCondition(key="task_type", match=MatchValue(value=task_type)),
            FieldCondition(key="task_type", match=MatchValue(value="all")),
        ]
    )
    try:
        results = await qdrant.search(
            collection_name=settings.qdrant_collection,
            query_vector=embedding(f"{task_type} {prompt} {essay}"),
            query_filter=query_filter,
            limit=limit,
            with_payload=True,
        )
    except Exception:
        return []
    finally:
        await qdrant.close()

    references: list[RetrievedReference] = []
    for result in results:
        payload = result.payload or {}
        references.append(
            RetrievedReference(
                title=str(payload.get("title", "Retrieved reference")),
                source=str(payload.get("source", "Qdrant")),
                text=str(payload.get("text", "")),
                score=float(result.score or 0),
            )
        )
    return references
