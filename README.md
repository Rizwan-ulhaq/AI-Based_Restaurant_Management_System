# Restaurant Management System

Python, Machine Learning, Deep Learning, FastAPI

A restaurant website and management system: the public site (menu,
specials, chefs, gallery, blog, table booking) plus an admin area for
looking after the menu, the team, blog posts and reservations. The admin
Insights page forecasts the next day's demand per dish and estimates
no-show risk on upcoming bookings, and keeps an eye on what guests are
saying in their messages.

## Features

- Public website with hero, about, why-us, menu with category filters,
  specials, events, testimonials, chefs, gallery and contact sections
- Blog with a list page and a page per post
- Book a Table form - reservations are saved and given a no-show estimate
- Accounts with two roles: admin and user
- Admin dashboard with counts for categories, items, chefs, posts,
  reservations and messages
- Admin CRUD for categories, menu items, chefs and blog posts, plus a
  reservations list with status controls
- Insights page: expected orders for tomorrow per dish, most popular
  dishes, no-show estimates for upcoming bookings, and a summary of
  guest-message sentiment

## Tech

- FastAPI and Jinja2 templates, SQLAlchemy with SQLite
- Bootstrap 5 front end (HTML, CSS and JavaScript in separate files)
- scikit-learn models in `app/ml/` - gradient boosting for demand, and a
  logistic regression averaged with a neural network (MLP) for no-show
  estimates; trained artifacts live in `app/artifacts/`

## Run

```bash
pip install -r requirements.txt
python train_models.py   # optional - artifacts are already included
python run.py
```

Open http://127.0.0.1:8000 - the database is created and seeded on first
start.

## Demo accounts

| Role  | Email              | Password |
|-------|--------------------|----------|
| Admin | rizwan@example.com | password |
| User  | khan@example.com   | password |

## Project layout

```
app/
  main.py          application entry point
  config.py        settings and site contact details
  models.py        database models
  seed.py          first-run seed data
  routes/          public pages, accounts and admin area
  ml/              features, forecast models and sentiment scoring
  artifacts/       trained model files and metrics
  templates/       Jinja2 templates
  static/          CSS, JavaScript, vendor files and images
train_models.py    retrains the models in app/artifacts/
tests/             pytest smoke tests
```
