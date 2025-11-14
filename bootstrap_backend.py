from __future__ import annotations

from pathlib import Path
from typing import Dict

ROOT = Path(__file__).parent.resolve()

BACKEND_CONTENT: Dict[str, str] = {
    "README.md": """# Smart Farm Management System (AGRICO)

## Aperçu
AGRICO est une plateforme de gestion agricole (web + mobile) destinée aux petits exploitants rwandais. Elle propose une API FastAPI, une interface React, une application mobile Expo et un mécanisme de synchronisation hors ligne.

## Prérequis
- Docker & docker-compose
- Node.js 18+ (pour développement local)
- Python 3.11+ si exécution sans Docker

## Lancement rapide (Docker)
```bash
cp backend/.env.example .env  # adapter valeurs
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
Les opérations hors ligne sont mises en file (`sync_queue`) avec un schéma `{ id_local, model, payload, op, timestamp, synced }`. Le backend `/api/v1/sync` applique un mode last-write-wins et signale les conflits.

## Limitations
- URLs API hardcodées pour le mobile (adapter en production).
- Module de résolution de conflit simple (dernier horodatage). Un futur travail pourra ajouter une fusion plus fine.
""",
    "deploy.md": """# Déploiement AGRICO

## VPS (Ubuntu)

1. Cloner le repo et exporter les variables d'environnement (`.env`).
2. Installer Docker + docker-compose.
3. Construire et lancer :
   ```bash
   docker-compose up --build -d
   ```
4. Configurer un reverse proxy Nginx avec certificats Let's Encrypt pointant vers `backend:8000` et `frontend:5173` (ou servir un build statique via nginx).
5. Pour servir en production, remplacer la commande backend par `gunicorn -k uvicorn.workers.UvicornWorker app.main:app`.

## Render / Heroku
- Backend : créer un service Web (deploy Dockerfile ou Buildpack) avec `DATABASE_URL`.
- Postgres : provisionner un add-on.
- Frontend : déployer un service static (Render Static Site) avec `npm install && npm run build`.

## Migrations
Sur le serveur :
```bash
docker-compose exec backend poetry run alembic upgrade head
```
""",
    "docker-compose.yml": """version: "3.9"
services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: agrico
      POSTGRES_USER: agrico
      POSTGRES_PASSWORD: agrico
    ports:
      - "5432:5432"
    volumes:
      - db_data:/var/lib/postgresql/data
  backend:
    build: ./backend
    env_file: .env
    depends_on:
      - postgres
    ports:
      - "8000:8000"
  frontend:
    build: ./frontend
    environment:
      VITE_API_BASE_URL: http://localhost:8000/api/v1
    ports:
      - "5173:5173"
    command: ["npm", "run", "dev", "--", "--host"]
volumes:
  db_data:
""",
    "backend/.env.example": """DATABASE_URL=postgresql://agrico:agrico@postgres:5432/agrico
SECRET_KEY=CHANGE_ME
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_MINUTES=10080
BACKEND_CORS_ORIGINS=http://localhost:5173,http://localhost:8000
""",
    "backend/pyproject.toml": """[tool.poetry]
name = "agrico-backend"
version = "0.1.0"
description = "Backend FastAPI pour AGRICO"
authors = ["AGRICO Team <team@agrico.local>"]
readme = "README.md"
package-mode = false

[tool.poetry.dependencies]
python = "^3.11"
fastapi = "^0.111.0"
uvicorn = {extras = ["standard"], version = "^0.30.1"}
python-dotenv = "^1.0.1"
pydantic = "^2.7.0"
pydantic-settings = "^2.2.1"
sqlalchemy = "^1.4.52"
psycopg2-binary = "^2.9.9"
alembic = "^1.13.1"
passlib = "^1.7.4"
python-jose = "^3.3.0"
bcrypt = "^4.1.2"
httpx = "^0.27.0"
pytest = "^8.2.1"
pytest-asyncio = "^0.23.7"

[tool.poetry.group.dev.dependencies]
black = "^24.4.2"
isort = "^5.13.2"
ruff = "^0.4.4"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
""",
    "backend/README.md": """# Backend AGRICO

## Configuration

1. Copier `.env.example` en `.env` et ajuster `DATABASE_URL`, `SECRET_KEY`.
2. Installer les dépendances : `poetry install`.
3. Démarrer Postgres (docker-compose recommandé).
4. Exécuter les migrations : `poetry run alembic upgrade head`.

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

## API Docs

- Swagger UI : http://localhost:8000/docs
- Redoc : http://localhost:8000/redoc
""",
    "backend/Dockerfile": """FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

RUN pip install --upgrade pip && pip install poetry

COPY pyproject.toml poetry.lock* /app/
RUN poetry install --no-root

COPY app /app/app
COPY alembic /app/alembic
COPY alembic.ini /app/

EXPOSE 8000

CMD ["poetry", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
""",
    "backend/docker-compose.yml": """version: "3.9"
services:
  backend:
    build: .
    env_file: ../.env
    ports:
      - "8000:8000"
    depends_on:
      - db
  db:
    image: postgres:16-alpine
    restart: always
    environment:
      POSTGRES_DB: agrico
      POSTGRES_USER: agrico
      POSTGRES_PASSWORD: agrico
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
volumes:
  postgres_data:
""",
    "backend/alembic.ini": """[alembic]
script_location = alembic
sqlalchemy.url = postgresql://agrico:agrico@localhost:5432/agrico

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console

[logger_sqlalchemy]
level = WARN
handlers = console
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers = console
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stdout,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)s %(name)s %(message)s
""",
    "backend/app/__init__.py": "",
    "backend/app/main.py": """from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db import base  # noqa
from app.api.v1 import router as api_router

app = FastAPI(
    title="AGRICO API",
    description="API FastAPI pour la gestion agricole AGRICO.",
    version="0.1.0",
)


@app.on_event("startup")
def on_startup() -> None:
    """Point d'extension pour de futures initialisations."""


@app.on_event("shutdown")
def on_shutdown() -> None:
    """Point d'extension pour fermer des ressources."""


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/healthz", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "environment": settings.ENVIRONMENT}
""",
    "backend/app/config.py": """from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    PROJECT_NAME: str = "AGRICO Backend"
    DATABASE_URL: str = "postgresql://agrico:agrico@localhost:5432/agrico"
    SECRET_KEY: str = "CHANGE_ME"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:8000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
""",
    "backend/app/auth.py": """from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.config import settings
from app.db.session import get_db
from app.models.user import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_token(subject: str, role: str, expires_delta: int) -> str:
    expire = datetime.utcnow() + timedelta(minutes=expires_delta)
    to_encode = {"exp": expire, "sub": subject, "role": role}
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")


def create_tokens(user: User) -> tuple[str, str]:
    access = create_token(str(user.id), user.role, settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh = create_token(str(user.id), user.role, settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    return access, refresh


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.get(User, user_id)


def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Identifiants invalides",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        user_id: str | None = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = get_user_by_id(db, int(user_id))
    if user is None:
        raise credentials_exception
    return user


def require_role(required: str):
    def role_checker(user: User = Depends(get_current_user)) -> User:
        allowed_roles = ["admin", "manager"] if required == "manager" else [required]
        if user.role not in allowed_roles and user.role != "admin":
            raise HTTPException(status_code=403, detail="Accès refusé")
        return user

    return role_checker
""",
    "backend/app/deps.py": """from fastapi import Depends
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db.session import get_db
from app.models.user import User


def get_db_session(db: Session = Depends(get_db)) -> Session:
    return db


def get_authenticated_user(current_user: User = Depends(get_current_user)) -> User:
    return current_user
""",
    "backend/app/db/__init__.py": "",
    "backend/app/db/base_class.py": """from sqlalchemy.orm import declarative_base

Base = declarative_base()
""",
    "backend/app/db/base.py": """# Importer Base et tous les modèles pour l'autogénération Alembic.
from app.db.base_class import Base  # noqa: F401
from app.models import user, farm, crop, livestock, sale, expense, sync  # noqa: F401
""",
    "backend/app/db/session.py": """from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings

engine = create_engine(settings.DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
""",
    "backend/app/models/__init__.py": "",
    "backend/app/models/user.py": """from sqlalchemy import Column, DateTime, Integer, String, func
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="farmer")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    farms = relationship("Farm", back_populates="owner", cascade="all, delete")
""",
    "backend/app/models/farm.py": """from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class Farm(Base):
    __tablename__ = "farms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=True)
    area_size_ha = Column(Float, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    owner = relationship("User", back_populates="farms")
    crops = relationship("CropRecord", back_populates="farm", cascade="all, delete-orphan")
    livestock = relationship(
        "LivestockRecord", back_populates="farm", cascade="all, delete-orphan"
    )
    sales = relationship("SaleRecord", back_populates="farm", cascade="all, delete-orphan")
    expenses = relationship(
        "ExpenseRecord", back_populates="farm", cascade="all, delete-orphan"
    )
""",
    "backend/app/models/crop.py": """from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class CropRecord(Base):
    __tablename__ = "crops"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False)
    crop_name = Column(String(255), nullable=False)
    planting_date = Column(Date, nullable=True)
    harvest_date = Column(Date, nullable=True)
    yield_kg = Column(Float, nullable=True)
    notes = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    farm = relationship("Farm", back_populates="crops")
""",
    "backend/app/models/livestock.py": """from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class LivestockRecord(Base):
    __tablename__ = "livestock"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False)
    animal_type = Column(String(100), nullable=False)
    health_status = Column(String(255), nullable=True)
    vaccination_date = Column(Date, nullable=True)
    production = Column(Float, nullable=True)
    notes = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    farm = relationship("Farm", back_populates="livestock")
""",
    "backend/app/models/sale.py": """from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class SaleRecord(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False)
    item = Column(String(255), nullable=False)
    quantity = Column(Float, nullable=True)
    amount = Column(Float, nullable=False)
    customer = Column(String(255), nullable=True)
    sale_date = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    farm = relationship("Farm", back_populates="sales")
""",
    "backend/app/models/expense.py": """from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class ExpenseRecord(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False)
    category = Column(String(255), nullable=False)
    description = Column(String(255), nullable=True)
    amount = Column(Float, nullable=False)
    expense_date = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    farm = relationship("Farm", back_populates="expenses")
""",
    "backend/app/models/sync.py": """from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, func
from sqlalchemy.orm import relationship

from app.db.base_class import Base


class SyncQueueItem(Base):
    __tablename__ = "sync_queue"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    model = Column(String(100), nullable=False)
    op = Column(String(20), nullable=False)
    payload = Column(JSON, nullable=False)
    client_timestamp = Column(DateTime(timezone=True), nullable=False)
    server_timestamp = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    status = Column(String(20), default="pending")
    conflict_flag = Column(String(100), nullable=True)

    user = relationship("User")
""",
    "backend/app/schemas/__init__.py": "",
    "backend/app/schemas/base.py": """from datetime import datetime
from pydantic import BaseModel


class TimestampedSchema(BaseModel):
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        orm_mode = True
""",
    "backend/app/schemas/auth.py": """from datetime import datetime
from pydantic import BaseModel, EmailStr


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_expires_in: int


class TokenPayload(BaseModel):
    sub: str
    exp: int
    role: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    created_at: datetime

    class Config:
        orm_mode = True
""",
    "backend/app/schemas/farm.py": """from datetime import datetime
from typing: Optional

from pydantic import BaseModel, Field


class FarmBase(BaseModel):
    name: str
    location: Optional[str] = None
    area_size_ha: Optional[float] = Field(default=None, ge=0)


class FarmCreate(FarmBase):
    owner_id: int


class FarmUpdate(FarmBase):
    pass


class FarmOut(FarmBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
""",
    ...
