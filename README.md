# Essay Checker

IELTS essay checking MVP with a Next.js frontend, FastAPI backend, PostgreSQL-ready persistence, Qdrant-ready retrieval, and OpenAI-ready scoring.

## What is included

- Essay submission for Task 1 Academic, Task 1 GT, and Task 2
- Estimated overall band score and criterion scores
- Parallel analysis agents for scoring, grammar, vocabulary, recommendations, improved version, and inline annotations
- History endpoint and UI
- Seeded IELTS-style reference data from public sources
- Docker Compose services for PostgreSQL and Qdrant
- Local fallback scoring so the app works before OpenAI and Qdrant are configured

## Quick Start

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000.

## Optional Services

```bash
docker compose up -d postgres qdrant
```

Set `DATABASE_URL`, `QDRANT_URL`, and `OPENAI_API_KEY` in `backend/.env`.

## Data Sources

Seed data is intentionally compact and attribution-friendly. It includes summarized/public-reference style material based on:

- IELTS Writing Task 2 band descriptors, public version: https://ielts.org/-/media/pdfs/writing-band-descriptors-task-2.ashx
- IELTS Writing Task 1 band descriptors, public version: https://ielts.ru/files/WritingT1.pdf
- IELTS public explanation of writing assessment criteria: https://ielts.org/news-and-insights/ielts-writing-band-descriptors-and-key-assessment-criteria
- Public IELTS sample essay collections such as IELTS-Blog and WriteBand for placeholder sample metadata.

Replace `backend/app/data/seed_data.json` with your own examiner-approved essays and feedback examples when ready.
