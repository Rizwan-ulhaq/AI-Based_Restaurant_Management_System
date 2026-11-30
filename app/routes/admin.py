"""Admin area: dashboard, content management and the Insights page."""
from __future__ import annotations

import re
from datetime import date, timedelta

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require_admin
from ..ml.models import forecaster, load_metrics, noshow
from ..models import (Blog, Category, Chef, ContactMessage, MenuItem,
                      Reservation, User)
from ..templating import templates

router = APIRouter(prefix="/admin")


def _ctx(request: Request, user: User, **extra) -> dict:
    ctx = {"request": request, "user": user}
    ctx.update(extra)
    return ctx


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


# ---------------------------------------------------------------- dashboard
@router.get("", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db),
              user: User = Depends(require_admin)):
    counts = {
        "categories": db.query(Category).count(),
        "menu_items": db.query(MenuItem).count(),
        "chefs": db.query(Chef).count(),
        "blogs": db.query(Blog).count(),
        "reservations": db.query(Reservation).count(),
        "messages": db.query(ContactMessage).count(),
    }
    upcoming = (db.query(Reservation)
                .filter(Reservation.date >= date.today().isoformat())
                .order_by(Reservation.date, Reservation.time).limit(5).all())
    return templates.TemplateResponse(request, "admin/dashboard.html", _ctx(
        request, user, counts=counts, upcoming=upcoming))


# --------------------------------------------------------------- categories
@router.get("/categories", response_class=HTMLResponse)
def categories(request: Request, db: Session = Depends(get_db),
               user: User = Depends(require_admin)):
    rows = db.query(Category).order_by(Category.id).all()
    return templates.TemplateResponse(request, "admin/categories.html", _ctx(
        request, user, categories=rows))


@router.post("/categories")
def category_create(db: Session = Depends(get_db),
                    user: User = Depends(require_admin),
                    name: str = Form(...)):
    db.add(Category(name=name.strip(), slug=_slugify(name)))
    db.commit()
    return RedirectResponse("/admin/categories", status_code=303)


@router.post("/categories/{cat_id}")
def category_update(cat_id: int, db: Session = Depends(get_db),
                    user: User = Depends(require_admin),
                    name: str = Form(...)):
    cat = db.get(Category, cat_id)
    if cat:
        cat.name = name.strip()
        cat.slug = _slugify(name)
        db.commit()
    return RedirectResponse("/admin/categories", status_code=303)


@router.post("/categories/{cat_id}/delete")
def category_delete(cat_id: int, db: Session = Depends(get_db),
                    user: User = Depends(require_admin)):
    cat = db.get(Category, cat_id)
    if cat:
        db.delete(cat)
        db.commit()
    return RedirectResponse("/admin/categories", status_code=303)


# -------------------------------------------------------------------- items
@router.get("/items", response_class=HTMLResponse)
def items(request: Request, db: Session = Depends(get_db),
          user: User = Depends(require_admin)):
    rows = db.query(MenuItem).order_by(MenuItem.id).all()
    cats = db.query(Category).order_by(Category.id).all()
    return templates.TemplateResponse(request, "admin/items.html", _ctx(
        request, user, items=rows, categories=cats, editing=None))


@router.get("/items/{item_id}/edit", response_class=HTMLResponse)
def item_edit(item_id: int, request: Request, db: Session = Depends(get_db),
              user: User = Depends(require_admin)):
    rows = db.query(MenuItem).order_by(MenuItem.id).all()
    cats = db.query(Category).order_by(Category.id).all()
    return templates.TemplateResponse(request, "admin/items.html", _ctx(
        request, user, items=rows, categories=cats,
        editing=db.get(MenuItem, item_id)))


@router.post("/items")
def item_save(db: Session = Depends(get_db),
              user: User = Depends(require_admin),
              item_id: int = Form(0), name: str = Form(...),
              price: float = Form(...), category_id: int = Form(...),
              image: str = Form(""), description: str = Form("")):
    if item_id:
        item = db.get(MenuItem, item_id)
        if item is None:
            return RedirectResponse("/admin/items", status_code=303)
    else:
        item = MenuItem()
        db.add(item)
    item.name, item.price = name.strip(), price
    item.category_id, item.image = category_id, image.strip()
    item.description = description.strip()
    db.commit()
    return RedirectResponse("/admin/items", status_code=303)


@router.post("/items/{item_id}/delete")
def item_delete(item_id: int, db: Session = Depends(get_db),
                user: User = Depends(require_admin)):
    item = db.get(MenuItem, item_id)
    if item:
        db.delete(item)
        db.commit()
    return RedirectResponse("/admin/items", status_code=303)


# -------------------------------------------------------------------- chefs
@router.get("/chefs", response_class=HTMLResponse)
def chefs(request: Request, db: Session = Depends(get_db),
          user: User = Depends(require_admin)):
    rows = db.query(Chef).order_by(Chef.id).all()
    return templates.TemplateResponse(request, "admin/chefs.html", _ctx(
        request, user, chefs=rows, editing=None))


@router.get("/chefs/{chef_id}/edit", response_class=HTMLResponse)
def chef_edit(chef_id: int, request: Request, db: Session = Depends(get_db),
              user: User = Depends(require_admin)):
    rows = db.query(Chef).order_by(Chef.id).all()
    return templates.TemplateResponse(request, "admin/chefs.html", _ctx(
        request, user, chefs=rows, editing=db.get(Chef, chef_id)))


@router.post("/chefs")
def chef_save(db: Session = Depends(get_db),
              user: User = Depends(require_admin),
              chef_id: int = Form(0), name: str = Form(...),
              specialty: str = Form(""), experience_years: int = Form(0),
              image: str = Form("")):
    if chef_id:
        chef = db.get(Chef, chef_id)
        if chef is None:
            return RedirectResponse("/admin/chefs", status_code=303)
    else:
        chef = Chef()
        db.add(chef)
    chef.name, chef.specialty = name.strip(), specialty.strip()
    chef.experience_years, chef.image = experience_years, image.strip()
    db.commit()
    return RedirectResponse("/admin/chefs", status_code=303)


@router.post("/chefs/{chef_id}/delete")
def chef_delete(chef_id: int, db: Session = Depends(get_db),
                user: User = Depends(require_admin)):
    chef = db.get(Chef, chef_id)
    if chef:
        db.delete(chef)
        db.commit()
    return RedirectResponse("/admin/chefs", status_code=303)


# -------------------------------------------------------------------- blogs
@router.get("/blogs", response_class=HTMLResponse)
def blogs(request: Request, db: Session = Depends(get_db),
          user: User = Depends(require_admin)):
    rows = db.query(Blog).order_by(Blog.created_at.desc()).all()
    return templates.TemplateResponse(request, "admin/blogs.html", _ctx(
        request, user, blogs=rows, editing=None))


@router.get("/blogs/{blog_id}/edit", response_class=HTMLResponse)
def blog_edit(blog_id: int, request: Request, db: Session = Depends(get_db),
              user: User = Depends(require_admin)):
    rows = db.query(Blog).order_by(Blog.created_at.desc()).all()
    return templates.TemplateResponse(request, "admin/blogs.html", _ctx(
        request, user, blogs=rows, editing=db.get(Blog, blog_id)))


@router.post("/blogs")
def blog_save(db: Session = Depends(get_db),
              user: User = Depends(require_admin),
              blog_id: int = Form(0), title: str = Form(...),
              author: str = Form(""), image: str = Form(""),
              content: str = Form(...)):
    if blog_id:
        blog = db.get(Blog, blog_id)
        if blog is None:
            return RedirectResponse("/admin/blogs", status_code=303)
    else:
        blog = Blog(slug=_slugify(title))
        db.add(blog)
    blog.title, blog.author = title.strip(), author.strip()
    blog.image, blog.content = image.strip(), content.strip()
    if not blog_id:
        base, slug, n = blog.slug, blog.slug, 2
        while db.query(Blog).filter(Blog.slug == slug).first():
            slug = f"{base}-{n}"
            n += 1
        blog.slug = slug
    db.commit()
    return RedirectResponse("/admin/blogs", status_code=303)


@router.post("/blogs/{blog_id}/delete")
def blog_delete(blog_id: int, db: Session = Depends(get_db),
                user: User = Depends(require_admin)):
    blog = db.get(Blog, blog_id)
    if blog:
        db.delete(blog)
        db.commit()
    return RedirectResponse("/admin/blogs", status_code=303)


# ------------------------------------------------------------- reservations
@router.get("/reservations", response_class=HTMLResponse)
def reservations(request: Request, db: Session = Depends(get_db),
                 user: User = Depends(require_admin)):
    rows = (db.query(Reservation)
            .order_by(Reservation.date.desc(), Reservation.time).all())
    return templates.TemplateResponse(request, "admin/reservations.html", _ctx(
        request, user, reservations=rows))


@router.post("/reservations/{res_id}/status")
def reservation_status(res_id: int, db: Session = Depends(get_db),
                       user: User = Depends(require_admin),
                       status: str = Form(...)):
    res = db.get(Reservation, res_id)
    if res and status in {"pending", "confirmed", "no_show", "done"}:
        res.status = status
        db.commit()
    return RedirectResponse("/admin/reservations", status_code=303)


@router.post("/reservations/{res_id}/delete")
def reservation_delete(res_id: int, db: Session = Depends(get_db),
                       user: User = Depends(require_admin)):
    res = db.get(Reservation, res_id)
    if res:
        db.delete(res)
        db.commit()
    return RedirectResponse("/admin/reservations", status_code=303)


# ----------------------------------------------------------------- insights
@router.get("/insights", response_class=HTMLResponse)
def insights(request: Request, db: Session = Depends(get_db),
             user: User = Depends(require_admin)):
    tomorrow = date.today() + timedelta(days=1)
    forecast = forecaster.forecast(tomorrow)
    total_expected = sum(r["predicted_orders"] for r in forecast)

    upcoming = (db.query(Reservation)
                .filter(Reservation.date >= date.today().isoformat(),
                        Reservation.status.in_(["pending", "confirmed"]))
                .order_by(Reservation.date, Reservation.time).all())
    risk_rows = []
    for res in upcoming:
        risk = res.no_show_risk
        if risk is None:
            day = date.fromisoformat(res.date)
            risk = noshow.estimate(
                party_size=res.guests, lead_time_hours=24.0,
                hour=int(res.time.split(":")[0]),
                is_weekend=1 if day.weekday() >= 5 else 0)
        risk_rows.append({"reservation": res, "risk": round(risk * 100)})
    avg_risk = (round(sum(r["risk"] for r in risk_rows) / len(risk_rows))
                if risk_rows else 0)

    messages = (db.query(ContactMessage)
                .order_by(ContactMessage.created_at.desc()).all())
    sentiment_counts = {"positive": 0, "neutral": 0, "negative": 0}
    for msg in messages:
        if msg.sentiment in sentiment_counts:
            sentiment_counts[msg.sentiment] += 1

    return templates.TemplateResponse(request, "admin/insights.html", _ctx(
        request, user,
        forecast=forecast[:8],
        forecast_date=tomorrow.strftime("%A, %d %B %Y"),
        total_expected=total_expected,
        popular=forecast[:3],
        risk_rows=risk_rows,
        avg_risk=avg_risk,
        sentiment_counts=sentiment_counts,
        recent_messages=messages[:5],
        metrics=load_metrics(),
    ))
