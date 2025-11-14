from fastapi import APIRouter, Depends, HTTPException, status
from jose import jwt
from sqlalchemy.orm import Session

from app.auth import create_tokens, get_current_user, hash_password, verify_password
from app.config import settings
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, RefreshRequest, Token, UserOut

router = APIRouter()


@router.post("/login", response_model=Token)
def login(*, db: Session = Depends(get_db), credentials: LoginRequest) -> Token:
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid login credentials")
    access, refresh = create_tokens(user)
    return Token(
        access_token=access,
        refresh_token=refresh,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        refresh_expires_in=settings.REFRESH_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/refresh", response_model=Token)
def refresh_token(request: RefreshRequest, db: Session = Depends(get_db)) -> Token:
    try:
        payload = jwt.decode(request.refresh_token, settings.SECRET_KEY, algorithms=["HS256"])
        user_id = int(payload["sub"])
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid refresh token") from exc
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    access, refresh = create_tokens(user)
    return Token(
        access_token=access,
        refresh_token=refresh,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        refresh_expires_in=settings.REFRESH_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/me", response_model=UserOut)
def read_profile(current_user: User = Depends(get_current_user)) -> UserOut:
    return current_user


@router.post("/register", response_model=UserOut, status_code=201)
def register_user(credentials: LoginRequest, db: Session = Depends(get_db)) -> UserOut:
    if db.query(User).filter(User.email == credentials.email).first():
        raise HTTPException(status_code=400, detail="User already exists")
    user = User(
        email=credentials.email,
        full_name=credentials.email.split("@")[0],
        hashed_password=hash_password(credentials.password),
        role="farmer",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
