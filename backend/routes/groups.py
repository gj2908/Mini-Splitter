from fastapi import APIRouter, HTTPException, Request
from typing import List
from datetime import datetime
from bson import ObjectId

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Group, GroupCreate

router = APIRouter()


@router.post("/", response_model=Group)
async def create_group(group: GroupCreate, request: Request):
    """Create a new group"""
    db = request.app.state.db
    group_dict = group.dict()
    group_dict["created_at"] = datetime.utcnow()
    
    # Validate member IDs exist
    for member_id in group_dict["member_ids"]:
        if not ObjectId.is_valid(member_id):
            raise HTTPException(status_code=400, detail=f"Invalid member ID: {member_id}")
        user = await db.users.find_one({"_id": ObjectId(member_id)})
        if not user:
            raise HTTPException(status_code=404, detail=f"Member not found: {member_id}")
    
    result = await db.groups.insert_one(group_dict)
    created_group = await db.groups.find_one({"_id": result.inserted_id})
    created_group["_id"] = str(created_group["_id"])
    
    return Group(**created_group)


@router.get("/", response_model=List[Group])
async def get_groups(request: Request, skip: int = 0, limit: int = 100):
    """Get all groups"""
    db = request.app.state.db
    cursor = db.groups.find().skip(skip).limit(limit).sort("created_at", -1)
    groups = []
    async for group in cursor:
        group["_id"] = str(group["_id"])
        groups.append(Group(**group))
    return groups


@router.get("/{group_id}", response_model=Group)
async def get_group(group_id: str, request: Request):
    """Get a specific group by ID"""
    db = request.app.state.db
    if not ObjectId.is_valid(group_id):
        raise HTTPException(status_code=400, detail="Invalid group ID")
    
    group = await db.groups.find_one({"_id": ObjectId(group_id)})
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    
    group["_id"] = str(group["_id"])
    return Group(**group)


@router.put("/{group_id}", response_model=Group)
async def update_group(group_id: str, group: GroupCreate, request: Request):
    """Update a group"""
    db = request.app.state.db
    if not ObjectId.is_valid(group_id):
        raise HTTPException(status_code=400, detail="Invalid group ID")
    
    # Validate member IDs exist
    for member_id in group.member_ids:
        if not ObjectId.is_valid(member_id):
            raise HTTPException(status_code=400, detail=f"Invalid member ID: {member_id}")
        user = await db.users.find_one({"_id": ObjectId(member_id)})
        if not user:
            raise HTTPException(status_code=404, detail=f"Member not found: {member_id}")
    
    result = await db.groups.update_one(
        {"_id": ObjectId(group_id)},
        {"$set": group.dict()}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Group not found")
    
    updated_group = await db.groups.find_one({"_id": ObjectId(group_id)})
    updated_group["_id"] = str(updated_group["_id"])
    return Group(**updated_group)


@router.delete("/{group_id}")
async def delete_group(group_id: str, request: Request):
    """Delete a group and all associated expenses"""
    db = request.app.state.db
    if not ObjectId.is_valid(group_id):
        raise HTTPException(status_code=400, detail="Invalid group ID")
    
    # Delete all expenses in this group
    await db.expenses.delete_many({"group_id": group_id})
    
    # Delete the group
    result = await db.groups.delete_one({"_id": ObjectId(group_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Group not found")
    
    return {"message": "Group and associated expenses deleted successfully"}


@router.post("/{group_id}/members/{user_id}")
async def add_member_to_group(group_id: str, user_id: str, request: Request):
    """Add a member to a group"""
    db = request.app.state.db
    if not ObjectId.is_valid(group_id) or not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid ID")
    
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    group = await db.groups.find_one({"_id": ObjectId(group_id)})
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    
    if user_id in group.get("member_ids", []):
        raise HTTPException(status_code=400, detail="User already in group")
    
    await db.groups.update_one(
        {"_id": ObjectId(group_id)},
        {"$addToSet": {"member_ids": user_id}}
    )
    
    return {"message": "Member added successfully"}


@router.delete("/{group_id}/members/{user_id}")
async def remove_member_from_group(group_id: str, user_id: str, request: Request):
    """Remove a member from a group"""
    db = request.app.state.db
    if not ObjectId.is_valid(group_id) or not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid ID")
    
    await db.groups.update_one(
        {"_id": ObjectId(group_id)},
        {"$pull": {"member_ids": user_id}}
    )
    
    return {"message": "Member removed successfully"}

