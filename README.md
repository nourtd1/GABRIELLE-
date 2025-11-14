# Smart Farm Management System (AGRICO)

## Overview
AGRICO is an agricultural management platform (web + mobile) designed for small-scale Rwandan farmers. It includes a FastAPI backend, React frontend, Expo mobile application, and offline synchronization mechanism.

## Prerequisites
- Docker & docker-compose
- Node.js 18+ (for development)
- Python 3.11+ if running outside Docker

## Environment Variables Setup
Create a `.env` file at the root with:
```
DATABASE_URL=postgresql://agrico:agrico@postgres:5432/agrico
SECRET_KEY=replace_with_a_secret_key
BACKEND_CORS_ORIGINS=["http://localhost:5173","http://localhost:8000"]
```

## Quick Start
```bash
docker-compose up --build
```
- API: http://localhost:8000
- Frontend: http://localhost:5173

## Manual Setup
### Backend
```bash
cd backend
poetry install
poetry run alembic upgrade head
poetry run uvicorn app.main:app --reload
```
### Frontend
```bash
cd frontend
npm install
npm run dev
```
### Mobile
```bash
cd mobile
npm install
npm run start
```

## Migrations
```bash
poetry run alembic revision --autogenerate -m "message"
poetry run alembic upgrade head
```

## Seed Data
```bash
poetry run python seed/seed_data.py
```

## Tests
- Backend: `poetry run pytest`
- Frontend: `npm test`

## Offline Synchronization
Offline operations are stored in a queue `{ id_local, model, payload, op, timestamp, synced }`. The backend `/api/v1/sync` endpoint applies a "last-write-wins" strategy and returns any conflicts.

## Limitations
- Hardcoded API URLs in mobile version (needs adaptation for remote deployment).
- Simple conflict resolution (last timestamp wins). More sophisticated merging can be added later.
