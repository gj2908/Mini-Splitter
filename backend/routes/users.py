from fastapi import APIRouter, HTTPException, Request
from typing import List
from datetime import datetime
from bson import ObjectId

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import User, UserCreate

router = APIRouter()


@router.post("/", response_model=User)
async def create_user(user: UserCreate, request: Request):
    """Create a new user"""
    db = request.app.state.db
    user_dict = user.dict()
    user_dict["created_at"] = datetime.utcnow()
    
    result = await db.users.insert_one(user_dict)
    created_user = await db.users.find_one({"_id": result.inserted_id})
    created_user["_id"] = str(created_user["_id"])
    
    return User(**created_user)


@router.get("/", response_model=List[User])
async def get_users(request: Request, skip: int = 0, limit: int = 100):
    """Get all users"""
    db = request.app.state.db
    cursor = db.users.find().skip(skip).limit(limit)
    users = []
    async for user in cursor:
        user["_id"] = str(user["_id"])
        users.append(User(**user))
    return users


@router.get("/{user_id}", response_model=User)
async def get_user(user_id: str, request: Request):
    """Get a specific user by ID"""
    db = request.app.state.db
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user["_id"] = str(user["_id"])
    return User(**user)


@router.put("/{user_id}", response_model=User)
async def update_user(user_id: str, user: UserCreate, request: Request):
    """Update a user"""
    db = request.app.state.db
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    result = await db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": user.dict()}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    updated_user = await db.users.find_one({"_id": ObjectId(user_id)})
    updated_user["_id"] = str(updated_user["_id"])
    return User(**updated_user)


@router.delete("/{user_id}")
async def delete_user(user_id: str, request: Request):
    """Delete a user"""
    db = request.app.state.db
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    result = await db.users.delete_one({"_id": ObjectId(user_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": "User deleted successfully"}

