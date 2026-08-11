from datetime import date
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ContactBase(BaseModel):
    first_name: str = Field(..., max_length=50, example="John")
    last_name: str = Field(..., max_length=50, example="Doe")
    email: EmailStr = Field(..., example="john.doe@example.com")
    phone_number: str = Field(..., max_length=20, example="+380991234567")
    birthday: date = Field(..., example="1995-05-15")
    additional_data: str | None = Field(default=None, example="Developer")


class ContactCreate(ContactBase):
    pass


class ContactUpdate(ContactBase):
    pass


class ContactResponse(ContactBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
