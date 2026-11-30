"""Public pages: home, blog list and detail, reservation and contact
form handling."""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import current_user
from ..ml.models import noshow
from ..ml.sentiment import analyze_sentiment
from ..models import (Blog, Category, Chef, ContactMessage, MenuItem,
                      Reservation, Testimonial, User)
from ..templating import templates

router = APIRouter()

# Featured dishes shown in the Specials tabs (menu name, tab title, image).
SPECIALS = [
    ("Chicken Biryani", "img/specials-1.png"),
    ("Chicken Karahi", "img/specials-2.png"),
    ("Chicken Tikka", "img/specials-3.png"),
    ("Malai Boti", "img/specials-4.png"),
    ("Kulfi Falooda", "img/specials-5.png"),
]


def _home_context(db: Session, user: User | None, request: Request,
                  **extra) -> dict:
    items = db.query(MenuItem).order_by(MenuItem.id).all()
    by_name = {item.name: item for item in items}
    ctx = {
        "request": request,
        "user": user,
        "categories": db.query(Category).order_by(Category.id).all(),
        "items": items,
        "chefs": db.query(Chef).order_by(Chef.id).all(),
        "blogs": db.query(Blog).order_by(Blog.created_at.desc()).all(),
        "testimonials": db.query(Testimonial).order_by(Testimonial.id).all(),
        "specials": [(by_name[name], image) for name, image in SPECIALS
                     if name in by_name],
    }
    ctx.update(extra)
    return ctx


@router.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db),
         user: User | None = Depends(current_user)):
    return templates.TemplateResponse(request, 
        "home.html", _home_context(db, user, request))


@router.get("/blogs", response_class=HTMLResponse)
def blog_list(request: Request, db: Session = Depends(get_db),
              user: User | None = Depends(current_user)):
    blogs = db.query(Blog).order_by(Blog.created_at.desc()).all()
    return templates.TemplateResponse(request, "blogs.html", {
        "request": request, "user": user, "blogs": blogs,
    })


@router.get("/blogs/{slug}", response_class=HTMLResponse)
def blog_detail(slug: str, request: Request, db: Session = Depends(get_db),
                user: User | None = Depends(current_user)):
    blog = db.query(Blog).filter(Blog.slug == slug).first()
    if blog is None:
        return RedirectResponse("/blogs", status_code=303)
    others = (db.query(Blog).filter(Blog.slug != slug)
              .order_by(Blog.created_at.desc()).limit(3).all())
    return templates.TemplateResponse(request, "blog_detail.html", {
        "request": request, "user": user, "blog": blog, "others": others,
        "paragraphs": [p for p in blog.content.split("\n\n") if p.strip()],
    })


@router.post("/book")
def book_table(request: Request, db: Session = Depends(get_db),
               user: User | None = Depends(current_user),
               name: str = Form(...), email: str = Form(""),
               phone: str = Form(""), date: str = Form(...),
               time: str = Form(...), guests: int = Form(...),
               message: str = Form("")):
    reservation = Reservation(name=name, email=email, phone=phone, date=date,
                              time=time, guests=guests, message=message)
    db.add(reservation)
    db.flush()
    reservation.no_show_risk = _estimate_risk(db, reservation)
    db.commit()
    return templates.TemplateResponse(request, 
        "home.html",
        _home_context(db, user, request,
                      booked=True),
        status_code=200)


def _estimate_risk(db: Session, reservation: Reservation) -> float:
    try:
        day = datetime.strptime(reservation.date, "%Y-%m-%d").date()
        hour = int(reservation.time.split(":")[0])
    except (ValueError, IndexError):
        return 0.0
    lead = max(0.5, (day - datetime.utcnow().date()).days * 24.0)
    past = (db.query(Reservation)
            .filter(Reservation.email == reservation.email,
                    Reservation.id != reservation.id).all())
    return noshow.estimate(
        party_size=reservation.guests,
        lead_time_hours=lead,
        hour=hour,
        is_weekend=1 if day.weekday() >= 5 else 0,
        previous_no_shows=sum(1 for r in past if r.status == "no_show"),
        previous_visits=sum(1 for r in past if r.status == "done"),
    )


@router.post("/contact")
def contact(request: Request, db: Session = Depends(get_db),
            user: User | None = Depends(current_user),
            name: str = Form(...), email: str = Form(""),
            message: str = Form(...)):
    db.add(ContactMessage(
        name=name, email=email, message=message,
        sentiment=analyze_sentiment(message)["label"]))
    db.commit()
    return templates.TemplateResponse(request, 
        "home.html",
        _home_context(db, user, request, message_sent=True),
        status_code=200)


@router.post("/newsletter")
def newsletter(request: Request, db: Session = Depends(get_db),
               email: str = Form(...)):
    db.add(ContactMessage(
        name="Newsletter", email=email,
        message=f"Newsletter subscription request from {email}.",
        sentiment="neutral"))
    db.commit()
    return RedirectResponse("/#contact", status_code=303)
