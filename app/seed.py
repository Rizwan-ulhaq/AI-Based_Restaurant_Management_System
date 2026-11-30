"""Seed data: accounts, categories, menu, team, blog posts, testimonials
and a few guest reservations and messages.

Runs once on an empty database. Only the restaurant's own people appear
in the sample content.
"""
from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy.orm import Session

from .ml.sentiment import analyze_sentiment
from .models import (Blog, Category, Chef, ContactMessage, MenuItem,
                     Reservation, Testimonial, User)
from .security import hash_password

CATEGORIES = ["Starters", "Mains", "BBQ", "Fast Food", "Desserts", "Drinks"]

# (name, price, category, image, description)
MENU = [
    ("Chicken Wings (6 pcs)", 320, "Starters", "img/dishes/chicken-wings.jpg",
     "Crispy wings tossed in your choice of sauce."),
    ("Chicken Biryani", 450, "Mains", "img/dishes/biryani.jpg",
     "Layered basmati rice with spiced chicken, saffron and fried onions, "
     "served with raita and salad."),
    ("Beef Pulao", 550, "Mains", "img/dishes/beef-pulao.jpg",
     "Beef simmered in a rich stock, then cooked with basmati rice and "
     "whole spices."),
    ("Chicken Roast", 650, "Mains", "img/dishes/chicken-roast.jpg",
     "Chicken marinated in house spices and roasted until crisp and golden."),
    ("Chicken Karahi", 1200, "Mains", "img/dishes/chicken-karahi.jpg",
     "Chicken wok-tossed with tomatoes, green chillies, ginger and fresh "
     "coriander."),
    ("Seekh Kebab (4 pcs)", 480, "BBQ", "img/dishes/seekh-kebab.jpg",
     "Hand-minced beef kebabs seasoned with green chillies and grilled "
     "over charcoal."),
    ("Chicken Tikka", 380, "BBQ", "img/dishes/chicken-tikka.jpg",
     "Chicken leg quarter marinated overnight and grilled over charcoal."),
    ("Malai Boti", 520, "BBQ", "img/dishes/malai-boti.jpg",
     "Creamy chicken cubes marinated in cream and white pepper, grilled "
     "until soft."),
    ("Zinger Burger", 350, "Fast Food", "img/dishes/zinger.jpg",
     "Crispy fried chicken fillet with house sauce in a toasted bun, "
     "served with fries."),
    ("Loaded Fries", 300, "Fast Food", "img/dishes/loaded-fries.jpg",
     "Fries topped with cheese sauce, chicken chunks and jalapenos."),
    ("Gulab Jamun (4 pcs)", 200, "Desserts", "img/dishes/gulab-jamun.jpg",
     "Soft milk dumplings soaked in warm rose syrup."),
    ("Kulfi Falooda", 300, "Desserts", "img/dishes/kulfi-falooda.jpg",
     "Traditional kulfi over vermicelli with basil seeds and rose syrup."),
    ("Mint Margarita", 180, "Drinks", "img/dishes/mint-margarita.jpg",
     "Fresh mint and lemon topped with soda, served over ice."),
    ("Fresh Lime Soda", 120, "Drinks", "img/dishes/fresh-lime-soda.webp",
     "Freshly squeezed lime topped with soda, sweet or salted."),
]

# (name, specialty, experience years, image)
CHEFS = [
    ("Rizwan", "Head Chef - Desi & BBQ", 12, "img/chefs/chefs-1.jpg"),
    ("Khan", "BBQ Specialist", 10, "img/chefs/chefs-2.jpg"),
    ("Ahmad", "Continental Chef", 8, "img/chefs/chefs-3.jpg"),
    ("Mosa", "Fast Food Chef", 6, "img/chefs/chef-4.jpg"),
]

BLOGS = [
    {
        "title": "The Secret Behind Our Chicken Biryani",
        "slug": "secret-behind-our-chicken-biryani",
        "author": "Rizwan",
        "image": "img/dishes/biryani.jpg",
        "content": (
            "Good biryani is built in layers, and there are no shortcuts. We "
            "start with aged basmati, soaked just long enough to cook through "
            "without breaking, and chicken marinated in yogurt, brown onions "
            "and our own ground spice mix.\n\n"
            "The pot is sealed and left on dum, so the rice finishes in steam "
            "and takes on the saffron milk, mint and fried onions layered "
            "through it. That slow finish is what gives every serving the "
            "mix of white and golden rice our regulars look for.\n\n"
            "It is served with raita and salad, the way it has been served "
            "here for years. If you order one dish on your first visit, make "
            "it this one."
        ),
    },
    {
        "title": "BBQ Nights: How Khan Grills the Perfect Tikka",
        "slug": "bbq-nights-perfect-tikka",
        "author": "Khan",
        "image": "img/dishes/chicken-tikka.jpg",
        "content": (
            "A good tikka is decided long before it meets the grill. The "
            "chicken is marinated overnight in yogurt, lemon, red chilli and "
            "mustard oil, so the seasoning goes all the way through instead "
            "of sitting on the surface.\n\n"
            "On the grill, patience matters more than flame. The coals are "
            "allowed to settle to a steady heat, the pieces are turned once, "
            "and the tikka rests for a few minutes before serving so the "
            "juices stay where they belong.\n\n"
            "BBQ nights run every evening from 6 PM. Come hungry, order the "
            "tikka with naan and mint chutney, and watch it come straight "
            "off the coals."
        ),
    },
    {
        "title": "Beef Pulao Fridays at Our Restaurant",
        "slug": "beef-pulao-fridays",
        "author": "Ahmad",
        "image": "img/dishes/beef-pulao.jpg",
        "content": (
            "Friday at our restaurant means one thing for most of our "
            "regulars: beef pulao. The stock is made fresh in the morning, "
            "with the beef simmered low and slow alongside whole spices "
            "until it turns rich and clear.\n\n"
            "The rice cooks in that stock, which is why pulao tastes deeper "
            "than it looks. Brown onions go on top at the end, and the pot "
            "rests before serving so every grain stays separate.\n\n"
            "It sells out most Fridays, so book a table ahead if pulao is "
            "the plan. We would rather warn you than disappoint you."
        ),
    },
]

# (name, role, quote, image)
TESTIMONIALS = [
    ("Rizwan", "Regular Guest",
     "The biryani tastes the same every single time, and that is harder "
     "than it sounds. This is our family's default place for dinner.",
     "img/testimonials/testimonials-1.jpg"),
    ("Khan", "Food Critic",
     "Proper charcoal flavour on the tikka, generous portions and honest "
     "prices. The BBQ here stands up to places charging twice as much.",
     "img/testimonials/testimonials-2.jpg"),
    ("Ahmad", "Happy Customer",
     "Booked a table for twelve on a Friday and everything was ready when "
     "we arrived. The pulao alone is worth the trip.",
     "img/testimonials/testimonials-3.jpg"),
    ("Mosa", "Event Guest",
     "We held a birthday dinner here and the staff handled everything. "
     "Great food, quick service and a relaxed atmosphere.",
     "img/testimonials/testimonials-4.jpg"),
]

# (name, email, message)
MESSAGES = [
    ("Rizwan", "rizwan@example.com",
     "The chicken karahi was delicious and the service was friendly. "
     "Best meal we have had in a long time."),
    ("Khan", "khan@example.com",
     "Great BBQ and fresh naan. The tikka was perfect, though the place "
     "was a little noisy on Friday night."),
    ("Ahmad", "ahmad@example.com",
     "Good food and fair prices. The pulao was tasty and the staff were "
     "quick to help."),
    ("Mosa", "mosa@example.com",
     "We waited a while for our order and the fries were cold by the time "
     "they arrived. The burger itself was good."),
    ("Khan", "khan@example.com",
     "Excellent zinger burger and a clean, pleasant place. We recommend "
     "it to everyone."),
    ("Rizwan", "rizwan@example.com",
     "Booked for a family dinner. Wonderful food, generous portions and "
     "the kids loved the kulfi falooda."),
]


def _slug(name: str) -> str:
    return name.lower().replace(" ", "-")


def seed(db: Session) -> None:
    if db.query(User).count():
        return

    db.add_all([
        User(name="Rizwan", email="rizwan@example.com",
             password_hash=hash_password("password"), role="admin"),
        User(name="Khan", email="khan@example.com",
             password_hash=hash_password("password"), role="user"),
    ])

    categories = {}
    for name in CATEGORIES:
        cat = Category(name=name, slug=_slug(name))
        db.add(cat)
        categories[name] = cat
    db.flush()

    for name, price, cat_name, image, desc in MENU:
        db.add(MenuItem(name=name, price=price, description=desc,
                        image=image, category_id=categories[cat_name].id))

    for name, specialty, years, image in CHEFS:
        db.add(Chef(name=name, specialty=specialty,
                    experience_years=years, image=image))

    for post in BLOGS:
        db.add(Blog(**post))

    for name, role, quote, image in TESTIMONIALS:
        db.add(Testimonial(name=name, role=role, quote=quote, image=image))

    for name, email, message in MESSAGES:
        db.add(ContactMessage(
            name=name, email=email, message=message,
            sentiment=analyze_sentiment(message)["label"]))

    today = date.today()
    sample_reservations = [
        ("Rizwan", "rizwan@example.com", 6, today + timedelta(days=1),
         "19:30", "confirmed"),
        ("Khan", "khan@example.com", 2, today + timedelta(days=1),
         "13:00", "pending"),
        ("Ahmad", "ahmad@example.com", 4, today + timedelta(days=2),
         "20:00", "confirmed"),
        ("Mosa", "mosa@example.com", 8, today + timedelta(days=3),
         "19:00", "pending"),
        ("Khan", "khan@example.com", 3, today - timedelta(days=2),
         "19:30", "done"),
        ("Ahmad", "ahmad@example.com", 5, today - timedelta(days=4),
         "20:30", "no_show"),
        ("Rizwan", "rizwan@example.com", 4, today - timedelta(days=6),
         "18:30", "done"),
    ]
    for name, email, guests, day, time, status in sample_reservations:
        db.add(Reservation(name=name, email=email, phone="", guests=guests,
                           date=day.isoformat(), time=time, status=status))

    db.commit()
