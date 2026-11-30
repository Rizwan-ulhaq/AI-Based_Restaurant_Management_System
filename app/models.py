"""Domain models for the restaurant: accounts, menu, team, reservations,
blog posts, testimonials and guest messages."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import (Column, DateTime, Float, ForeignKey, Integer, String,
                        Text)
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    password_hash = Column(String(200), nullable=False)
    role = Column(String(20), default="user")  # "admin" or "user"
    created_at = Column(DateTime, default=datetime.utcnow)


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    items = relationship("MenuItem", back_populates="category",
                         cascade="all, delete-orphan")

    @property
    def filter_class(self) -> str:
        return f"filter-{self.slug}"


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False)
    price = Column(Float, nullable=False)
    description = Column(Text, default="")
    image = Column(String(255), default="")
    category_id = Column(Integer, ForeignKey("categories.id"))
    category = relationship("Category", back_populates="items")

    @property
    def price_display(self) -> str:
        return f"${self.price:,.0f}"


class Chef(Base):
    __tablename__ = "chefs"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    specialty = Column(String(150), default="")
    experience_years = Column(Integer, default=0)
    image = Column(String(255), default="")


class Blog(Base):
    __tablename__ = "blogs"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(220), unique=True, nullable=False, index=True)
    author = Column(String(100), default="")
    image = Column(String(255), default="")
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    @property
    def excerpt(self) -> str:
        first = self.content.strip().split("\n\n")[0]
        return first[:160] + ("..." if len(first) > 160 else "")


class Testimonial(Base):
    __tablename__ = "testimonials"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    role = Column(String(100), default="")
    quote = Column(Text, nullable=False)
    image = Column(String(255), default="")


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), default="")
    phone = Column(String(30), default="")
    date = Column(String(20), nullable=False)   # YYYY-MM-DD
    time = Column(String(10), nullable=False)   # HH:MM
    guests = Column(Integer, nullable=False, default=2)
    message = Column(Text, default="")
    status = Column(String(20), default="pending")  # pending/confirmed/no_show/done
    no_show_risk = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ContactMessage(Base):
    __tablename__ = "contact_messages"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), default="")
    message = Column(Text, nullable=False)
    sentiment = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
