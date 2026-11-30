"""Jinja2 template environment shared by all route modules."""
from __future__ import annotations

from fastapi.templating import Jinja2Templates

from .config import BASE_DIR, CONTACT_EMAIL, CONTACT_PHONE, SOCIAL_LINKS

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
templates.env.globals.update(
    contact_email=CONTACT_EMAIL,
    contact_phone=CONTACT_PHONE,
    social_links=SOCIAL_LINKS,
)
