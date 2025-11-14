# Smart Farm Management System (AGRICO)

## Aperçu
AGRICO est une plateforme de gestion agricole (web + mobile) destinée aux petits exploitants rwandais. Elle comprend une API FastAPI, un frontend React, une application mobile Expo et un mécanisme de synchronisation hors ligne.

## Prérequis
- Docker & docker-compose
- Node.js 18+ (pour développement)
- Python 3.11+ si exécution hors Docker

## Configuration des variables d'environnement
Créer un fichier `.env` à la racine avec :
```
DATABASE_URL=postgresql://agrico:agrico@postgres:5432/agrico
SECRET_KEY=remplacer_par_une_cle_secrete
BACKEND_CORS_ORIGINS=["http://localhost:5173","http://localhost:8000"]
```

## Lancement rapide
```bash
docker-compose up --build
```
- API : http://localhost:8000
- Frontend : http://localhost:5173

## Lancement manuel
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

## Seed
```bash
poetry run python seed/seed_data.py
```

## Tests
- Backend : `poetry run pytest`
- Frontend : `npm test`

## Synchronisation hors ligne
Les opérations hors ligne sont stockées dans une file `{ id_local, model, payload, op, timestamp, synced }`. Le backend `/api/v1/sync` applique une stratégie "last-write-wins" et renvoie les conflits éventuels.

## Limitations
- URLs API codées en dur pour la version mobile (à adapter pour un déploiement distant).
- Résolution de conflit simple (dernier horodatage). Une fusion plus fine pourra être ajoutée ultérieurement.
