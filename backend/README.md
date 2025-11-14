# Backend AGRICO

## Configuration

1. Copier `.env.example` (à créer au besoin) vers `.env` et définir `DATABASE_URL`, `SECRET_KEY`.
2. Installer les dépendances : `poetry install`.
3. Démarrer PostgreSQL (via Docker ou service local).
4. Appliquer les migrations : `poetry run alembic upgrade head`.

## Lancement

```bash
poetry run uvicorn app.main:app --reload
```

## Tests

```bash
poetry run pytest
```

## Seed

```bash
poetry run python seed/seed_data.py
```

## Exemples `curl`

Créer un utilisateur :
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@agrico.rw","password":"password123"}'
```

Authentifier et obtenir un jeton :
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@agrico.rw","password":"password123"}'
```

Créer une ferme (remplacer TOKEN par le jeton reçu) :
```bash
curl -X POST http://localhost:8000/api/v1/farms \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Ferme test","location":"Kigali","area_size_ha":1.5,"owner_id":1}'
```

## API Docs

- Swagger UI : http://localhost:8000/docs
- Redoc : http://localhost:8000/redoc
