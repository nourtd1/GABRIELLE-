from datetime import datetime, timedelta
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
    access = create_token(
        subject=str(user.id),
        role=user.role,
        expires_delta=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
    )
    refresh = create_token(
        subject=str(user.id),
        role=user.role,
        expires_delta=settings.REFRESH_TOKEN_EXPIRE_MINUTES,
    )
    return access, refresh


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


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
    except JWTError as exc:
        raise credentials_exception from exc
    user = get_user_by_id(db, int(user_id))
    if user is None:
        raise credentials_exception
    return user


def require_role(required: str):
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role == "admin":
            return user
        if required == "manager" and user.role in ("manager", "admin"):
            return user
        if user.role != required:
            raise HTTPException(status_code=403, detail="Accès refusé")
        return user

    return checker
