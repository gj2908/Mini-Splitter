from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class UserBase(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None


class UserCreate(UserBase):
    pass


class User(UserBase):
    id: Optional[str] = Field(default=None, alias="_id")

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class GroupBase(BaseModel):
    name: str
    description: Optional[str] = None


class GroupCreate(GroupBase):
    member_ids: List[str] = []


class Group(GroupBase):
    id: Optional[str] = Field(default=None, alias="_id")
    member_ids: List[str] = []
    created_at: Optional[datetime] = None
    created_by: Optional[str] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class ExpenseShare(BaseModel):
    user_id: str
    amount: float
    paid_share: Optional[float] = 0  # How much this user actually paid
    owed_share: Optional[float] = 0  # How much this user owes


class ExpenseBase(BaseModel):
    description: str
    amount: float
    group_id: str
    paid_by: str  # User ID who paid
    shares: List[ExpenseShare]


class ExpenseCreate(ExpenseBase):
    date: Optional[datetime] = None


class Expense(ExpenseBase):
    id: Optional[str] = Field(default=None, alias="_id")
    date: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class Debt(BaseModel):
    from_user_id: str
    to_user_id: str
    amount: float
    group_id: Optional[str] = None


class SimplifiedDebt(BaseModel):
    from_user: str
    to_user: str
    amount: float
    group_id: Optional[str] = None

