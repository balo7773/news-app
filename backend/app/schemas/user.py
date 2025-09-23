# This file defines the Pydantic schemas for the User model.
# It carefully separates data for creation (with password) from data for reading (without password).
from pydantic import BaseModel, EmailStr


# Shared properties
class UserBase(BaseModel):
    email: EmailStr


# Properties to receive via API on creation
class UserCreate(UserBase):
    password: str


# Properties to return to client
class UserRead(UserBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True


# Properties to receive via API on update
class UserUpdate(BaseModel):
    is_active: bool | None = None