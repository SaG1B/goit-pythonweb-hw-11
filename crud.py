from datetime import date, timedelta
from sqlalchemy import extract, or_
from sqlalchemy.orm import Session

from models import Contact
from schemas import ContactCreate, ContactUpdate


def get_contacts(
    db: Session, skip: int = 0, limit: int = 100, search: str | None = None
):
    query = db.query(Contact)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Contact.first_name.ilike(pattern),
                Contact.last_name.ilike(pattern),
                Contact.email.ilike(pattern),
            )
        )
    return query.offset(skip).limit(limit).all()


def get_contact_by_id(db: Session, contact_id: int):
    return db.query(Contact).filter(Contact.id == contact_id).first()


def get_contact_by_email(db: Session, email: str):
    return db.query(Contact).filter(Contact.email == email).first()


def create_contact(db: Session, contact: ContactCreate):
    db_contact = Contact(**contact.model_dump())
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact


def update_contact(db: Session, contact_id: int, contact_update: ContactUpdate):
    db_contact = get_contact_by_id(db, contact_id)
    if not db_contact:
        return None
    for key, value in contact_update.model_dump().items():
        setattr(db_contact, key, value)
    db.commit()
    db.refresh(db_contact)
    return db_contact


def delete_contact(db: Session, contact_id: int):
    db_contact = get_contact_by_id(db, contact_id)
    if not db_contact:
        return None
    db.delete(db_contact)
    db.commit()
    return db_contact


def get_upcoming_birthdays(db: Session):
    today = date.today()
    next_week_dates = [today + timedelta(days=i) for i in range(8)]

    filters = [
        (extract("month", Contact.birthday) == d.month)
        & (extract("day", Contact.birthday) == d.day)
        for d in next_week_dates
    ]
    return db.query(Contact).filter(or_(*filters)).all()
