from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    email: EmailStr


class TokenData(BaseModel):
    sub: Optional[str] = None


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    description: str = Field("", max_length=1000)


class TaskUpdate(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    description: str = Field("", max_length=1000)
    completed: bool


class TaskCompleteUpdate(BaseModel):
    completed: bool = True


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    completed: bool
    created_at: str
    admin_id: int


class AdminOut(BaseModel):
    id: int
    email: EmailStr
