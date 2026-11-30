"""Registration, login and logout.

Login and registration share a single page (auth/auth.html): the ``mode``
value decides which form is shown first, and the two forms switch in
place. The /login and /register URLs both render that page.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import COOKIE_NAME, current_user
from ..models import User
from ..security import hash_password, make_token, verify_password
from ..templating import templates

router = APIRouter()


def _redirect_with_cookie(user: User) -> RedirectResponse:
    target = "/admin" if user.role == "admin" else "/"
    resp = RedirectResponse(target, status_code=303)
    resp.set_cookie(COOKIE_NAME, make_token(user.id),
                    httponly=True, max_age=60 * 60 * 24 * 7)
    return resp


def _auth_page(request: Request, mode: str, **extra):
    context = {"request": request, "user": None, "mode": mode}
    context.update(extra)
    return templates.TemplateResponse(request, "auth/auth.html", context)


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, user: User | None = Depends(current_user)):
    if user is not None:
        return RedirectResponse("/admin" if user.role == "admin" else "/",
                                status_code=303)
    return _auth_page(request, "login")


@router.post("/login")
def login(request: Request, db: Session = Depends(get_db),
          email: str = Form(...), password: str = Form(...)):
    user = db.query(User).filter(User.email == email.strip().lower()).first()
    if user is None or not verify_password(password, user.password_hash):
        return _auth_page(request, "login",
                          login_error="Email or password is incorrect.")
    return _redirect_with_cookie(user)


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request, user: User | None = Depends(current_user)):
    if user is not None:
        return RedirectResponse("/", status_code=303)
    return _auth_page(request, "register")


@router.post("/register")
def register(request: Request, db: Session = Depends(get_db),
             name: str = Form(...), email: str = Form(...),
             password: str = Form(...)):
    email = email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        return _auth_page(
            request, "register",
            register_error="An account with this email already exists.")
    user = User(name=name.strip(), email=email,
                password_hash=hash_password(password), role="user")
    db.add(user)
    db.commit()
    db.refresh(user)
    return _redirect_with_cookie(user)


@router.get("/logout")
def logout():
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie(COOKIE_NAME)
    return resp
