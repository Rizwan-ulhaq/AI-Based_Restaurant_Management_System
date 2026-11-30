"""Shared request dependencies: current user and admin guard."""
from __future__ import annotations

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .database import get_db
from .models import User
from .security import read_token

COOKIE_NAME = "session"


def current_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    uid = read_token(request.cookies.get(COOKIE_NAME))
    if uid is None:
        return None
    return db.get(User, uid)


def require_login(user: User | None = Depends(current_user)) -> User:
    if user is None:
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    return user


def require_admin(user: User | None = Depends(current_user)) -> User:
    if user is None:
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    if user.role != "admin":
        raise HTTPException(status_code=303, headers={"Location": "/"})
    return user
