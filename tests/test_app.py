"""Smoke tests for the site: public pages, booking, accounts and admin.

Run with:  python -m pytest tests/ -q
Uses a throwaway database (RESTAURANT_DB_URL) so the real one is
untouched.
"""
from __future__ import annotations

import os
import tempfile

os.environ["RESTAURANT_DB_URL"] = (
    "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db")
)

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)


def test_home_page_loads_with_menu():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Welcome to" in resp.text
    assert "Chicken Biryani" in resp.text
    assert "Chicken Karahi" in resp.text
    # Dish photo from the menu section resolves as a static file.
    assert "/static/img/dishes/biryani.jpg" in resp.text
    photo = client.get("/static/img/dishes/biryani.jpg")
    assert photo.status_code == 200


def test_contact_details_are_the_public_ones():
    resp = client.get("/")
    assert "example@gmail.com" in resp.text
    assert "+92313****972" in resp.text


def test_blog_pages():
    listing = client.get("/blogs")
    assert listing.status_code == 200
    assert "The Secret Behind Our Chicken Biryani" in listing.text
    detail = client.get("/blogs/secret-behind-our-chicken-biryani")
    assert detail.status_code == 200
    assert "aged basmati" in detail.text


def test_booking_is_saved():
    resp = client.post("/book", data={
        "name": "Khan", "email": "khan@example.com", "phone": "0300",
        "date": "2030-01-10", "time": "19:30", "guests": 4, "message": "",
    })
    assert resp.status_code == 200
    assert "table request has been received" in resp.text


def test_login_and_admin_insights():
    page = client.get("/login")
    assert page.status_code == 200

    # Admin signs in and reaches the dashboard and the Insights page.
    resp = client.post("/login", data={
        "email": "rizwan@example.com", "password": "password",
    }, follow_redirects=False)
    assert resp.status_code == 303
    assert resp.headers["location"] == "/admin"

    dash = client.get("/admin")
    assert dash.status_code == 200
    assert "Dashboard" in dash.text

    insights = client.get("/admin/insights")
    assert insights.status_code == 200
    assert "Expected demand" in insights.text
    assert "Chicken Biryani" in insights.text

    client.get("/logout")


def test_admin_area_blocks_guests():
    resp = client.get("/admin", follow_redirects=False)
    assert resp.status_code in (303, 401, 403)
