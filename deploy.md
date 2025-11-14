# Déploiement AGRICO

## VPS (Ubuntu)

1. Cloner le dépôt et copier `.env.example` vers `.env`.
2. Installer Docker et docker-compose.
3. Construire et lancer :
   ```bash
   docker-compose up --build -d
   ```
4. Configurer un reverse proxy Nginx avec certificats Let's Encrypt vers `backend:8000` et le build statique du frontend (ou conserver Vite en mode dev pour les tests).
5. Pour la production, exécuter le backend via Gunicorn :
   ```bash
   docker-compose exec backend poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

## Render / Heroku
- Créer un service Web pour le backend (Dockerfile) et fournir `DATABASE_URL`.
- Provisionner une base PostgreSQL.
- Déployer le frontend sur un service statique (build Vite) ou via Netlify.

## Migrations
```bash
docker-compose exec backend poetry run alembic upgrade head
```
