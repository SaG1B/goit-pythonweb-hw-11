from datetime import date, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import extract, or_, and_

import models
import schemas
from auth import get_password_hash


# --- Робота з користувачами ---

def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    hashed_password = get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user_refresh_token(db: Session, user: models.User, token: Optional[str]):
    user.refresh_token = token
    db.commit()


# --- Робота з контактами (з прив'язкою до user_id) ---

def create_contact(db: Session, contact: schemas.ContactCreate, user_id: int) -> models.Contact:
    db_contact = models.Contact(**contact.model_dump(), user_id=user_id)
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact


def get_contacts(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    email: Optional[str] = None,
) -> list[models.Contact]:
    query = db.query(models.Contact).filter(models.Contact.user_id == user_id)

    if first_name:
        query = query.filter(models.Contact.first_name.ilike(f"%{first_name}%"))
    if last_name:
        query = query.filter(models.Contact.last_name.ilike(f"%{last_name}%"))
    if email:
        query = query.filter(models.Contact.email.ilike(f"%{email}%"))

    return query.offset(skip).limit(limit).all()


def get_contact_by_id(db: Session, contact_id: int, user_id: int) -> Optional[models.Contact]:
    return (
        db.query(models.Contact)
        .filter(models.Contact.id == contact_id, models.Contact.user_id == user_id)
        .first()
    )


def update_contact(
    db: Session, contact_id: int, contact_data: schemas.ContactUpdate, user_id: int
) -> Optional[models.Contact]:
    db_contact = get_contact_by_id(db, contact_id, user_id)
    if not db_contact:
        return None

    for key, value in contact_data.model_dump().items():
        setattr(db_contact, key, value)

    db.commit()
    db.refresh(db_contact)
    return db_contact


def delete_contact(db: Session, contact_id: int, user_id: int) -> Optional[models.Contact]:
    db_contact = get_contact_by_id(db, contact_id, user_id)
    if not db_contact:
        return None

    db.delete(db_contact)
    db.commit()
    return db_contact


def get_upcoming_birthdays(db: Session, user_id: int) -> list[models.Contact]:
    today = date.today()
    next_week = today + timedelta(days=7)

    contacts = db.query(models.Contact).filter(models.Contact.user_id == user_id).all()
    upcoming = []

    for contact in contacts:
        bday = contact.birthday
        try:
            bday_this_year = bday.replace(year=today.year)
        except ValueError:
            # Обробка 29 лютого для невисокосного року
            bday_this_year = bday.replace(year=today.year, day=28)

        if today <= bday_this_year <= next_week:
            upcoming.append(contact)

    return upcoming