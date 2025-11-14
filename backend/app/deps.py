from fastapi import Depends
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db.session import get_db
from app.models.user import User


def get_db_session(db: Session = Depends(get_db)) -> Session:
    return db


def get_authenticated_user(current_user: User = Depends(get_current_user)) -> User:
    return current_user
