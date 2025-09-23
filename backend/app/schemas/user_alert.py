# This file defines the Pydantic schemas for the UserAlert model.
# These schemas are used for creating and reading user alert settings via the API.
from pydantic import BaseModel


# Shared properties
class UserAlertBase(BaseModel):
    category_id: int | None = None
    source_id: int | None = None


# Properties to receive on item creation
class UserAlertCreate(UserAlertBase):
    pass


# Properties to return to client
class UserAlertRead(UserAlertBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True