from typing import List
from database import get_db
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

import crud
from schemas import ContactCreate, ContactResponse, ContactUpdate

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.post(
    "/", response_model=ContactResponse, status_code=status.HTTP_201_CREATED
)
def create_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    if crud.get_contact_by_email(db, email=contact.email):
        raise HTTPException(
            status_code=400, detail="Contact with this email already exists."
        )
    return crud.create_contact(db=db, contact=contact)


@router.get("/", response_model=List[ContactResponse])
def read_contacts(
    skip: int = 0,
    limit: int = 100,
    search: str | None = Query(
        default=None,
        description="Search by first name, last name, or email",
    ),
    db: Session = Depends(get_db),
):
    return crud.get_contacts(db, skip=skip, limit=limit, search=search)


@router.get("/upcoming-birthdays", response_model=List[ContactResponse])
def get_upcoming_birthdays(db: Session = Depends(get_db)):
    return crud.get_upcoming_birthdays(db)


@router.get("/{contact_id}", response_model=ContactResponse)
def read_contact(contact_id: int, db: Session = Depends(get_db)):
    db_contact = crud.get_contact_by_id(db, contact_id=contact_id)
    if db_contact is None:
        raise HTTPException(status_code=404, detail="Contact not found.")
    return db_contact


@router.put("/{contact_id}", response_model=ContactResponse)
def update_contact(
    contact_id: int, contact: ContactUpdate, db: Session = Depends(get_db)
):
    db_contact = crud.update_contact(
        db, contact_id=contact_id, contact_update=contact
    )
    if db_contact is None:
        raise HTTPException(status_code=404, detail="Contact not found.")
    return db_contact


@router.delete("/{contact_id}", response_model=ContactResponse)
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    db_contact = crud.delete_contact(db, contact_id=contact_id)
    if db_contact is None:
        raise HTTPException(status_code=404, detail="Contact not found.")
    return db_contact
