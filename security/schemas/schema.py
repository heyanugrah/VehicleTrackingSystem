from typing import Optional
from pydantic import BaseModel

class UserBase(BaseModel):
    username: str
    email: Optional[str] = None
    role: str
    disabled: Optional[bool] = False

# Used when returning user data to the client (includes DB ID, excludes password)
class User(UserBase):
    id: int
    # Tells Pydantic to read data from SQLAlchemy objects
    model_config = {"from_attributes": True}

class Token(BaseModel):
    access_token: str
    token_type: str


class UserCreate(UserBase):
    password: str