"""Application settings and site-wide constants."""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

DATABASE_URL = os.environ.get(
    "RESTAURANT_DB_URL", f"sqlite:///{PROJECT_DIR / 'restaurant.db'}"
)
SECRET_KEY = os.environ.get("RESTAURANT_SECRET", "restaurant-dev-secret")

# Public contact details shown across the site.
SITE_NAME = "Restaurantly"
CONTACT_EMAIL = "example@gmail.com"
CONTACT_PHONE = "+92313****972"
CONTACT_LOCATION = "Islamabad"
OPEN_HOURS = "Monday-Saturday: 11:00 AM - 11:00 PM"

SOCIAL_LINKS = {
    "twitter-x": "https://x.com",
    "facebook": "https://www.facebook.com",
    "instagram": "https://www.instagram.com",
    "linkedin": "https://www.linkedin.com",
}
