from fastapi import APIRouter, HTTPException, Request
from typing import List
from bson import ObjectId

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Expense, SimplifiedDebt, Debt
from debt_calculator import calculate_debts_from_expenses, simplify_debts

router = APIRouter()


@router.get("/group/{group_id}", response_model=List[SimplifiedDebt])
async def get_group_debts(group_id: str, request: Request):
    """Get simplified debts for a specific group"""
    db = request.app.state.db
    if not ObjectId.is_valid(group_id):
        raise HTTPException(status_code=400, detail="Invalid group ID")
    
    group = await db.groups.find_one({"_id": ObjectId(group_id)})
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    
    # Get all expenses for this group
    cursor = db.expenses.find({"group_id": group_id})
    expenses = []
    async for expense in cursor:
        expense["_id"] = str(expense["_id"])
        expenses.append(Expense(**expense))
    
    # Calculate debts
    all_debts = calculate_debts_from_expenses(expenses)
    
    # Simplify debts
    simplified = simplify_debts(all_debts)
    
    return simplified


@router.get("/user/{user_id}", response_model=List[SimplifiedDebt])
async def get_user_debts(user_id: str, request: Request):
    """Get all debts involving a specific user"""
    db = request.app.state.db
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid user ID")
    
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get all groups the user is in
    groups_cursor = db.groups.find({"member_ids": user_id})
    group_ids = []
    async for group in groups_cursor:
        group_ids.append(str(group["_id"]))
    
    if not group_ids:
        return []
    
    # Get all expenses from these groups
    cursor = db.expenses.find({"group_id": {"$in": group_ids}})
    expenses = []
    async for expense in cursor:
        expense["_id"] = str(expense["_id"])
        expenses.append(Expense(**expense))
    
    # Calculate and simplify debts
    all_debts = calculate_debts_from_expenses(expenses)
    
    # Filter to only include debts involving this user
    user_debts = [
        debt for debt in all_debts
        if debt.from_user_id == user_id or debt.to_user_id == user_id
    ]
    
    simplified = simplify_debts(user_debts)
    
    return simplified


@router.get("/group/{group_id}/detailed", response_model=List[Debt])
async def get_group_debts_detailed(group_id: str, request: Request):
    """Get detailed (non-simplified) debts for a specific group"""
    db = request.app.state.db
    if not ObjectId.is_valid(group_id):
        raise HTTPException(status_code=400, detail="Invalid group ID")
    
    group = await db.groups.find_one({"_id": ObjectId(group_id)})
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    
    # Get all expenses for this group
    cursor = db.expenses.find({"group_id": group_id})
    expenses = []
    async for expense in cursor:
        expense["_id"] = str(expense["_id"])
        expenses.append(Expense(**expense))
    
    # Calculate debts
    all_debts = calculate_debts_from_expenses(expenses)
    
    return all_debts

