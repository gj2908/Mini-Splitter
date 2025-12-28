from fastapi import APIRouter, HTTPException, Request
from typing import List
from datetime import datetime
from bson import ObjectId

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Expense, ExpenseCreate

router = APIRouter()


@router.post("/", response_model=Expense)
async def create_expense(expense: ExpenseCreate, request: Request):
    """Create a new expense"""
    db = request.app.state.db
    # Validate group exists
    if not ObjectId.is_valid(expense.group_id):
        raise HTTPException(status_code=400, detail="Invalid group ID")
    
    group = await db.groups.find_one({"_id": ObjectId(expense.group_id)})
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    
    # Validate paid_by user exists
    if not ObjectId.is_valid(expense.paid_by):
        raise HTTPException(status_code=400, detail="Invalid paid_by user ID")
    
    paid_by_user = await db.users.find_one({"_id": ObjectId(expense.paid_by)})
    if not paid_by_user:
        raise HTTPException(status_code=404, detail="User who paid not found")
    
    # Validate all share users exist and calculate shares if needed
    total_shares = 0
    for share in expense.shares:
        if not ObjectId.is_valid(share.user_id):
            raise HTTPException(status_code=400, detail=f"Invalid user ID: {share.user_id}")
        user = await db.users.find_one({"_id": ObjectId(share.user_id)})
        if not user:
            raise HTTPException(status_code=404, detail=f"User not found: {share.user_id}")
        
        # If owed_share is 0, assume equal split among all shares
        total_shares += share.owed_share if share.owed_share > 0 else 1
    
    # Normalize shares - if all owed_share are 0, split equally
    expense_dict = expense.dict()
    shares_list = expense_dict["shares"]
    
    if total_shares == 0:
        num_shares = len(shares_list) if shares_list else len(group.get("member_ids", []))
        if num_shares == 0:
            raise HTTPException(status_code=400, detail="No members in group to split expense")
        share_amount = expense.amount / num_shares
        # Update shares with equal split
        for share_dict in shares_list:
            share_dict["owed_share"] = share_amount
    else:
        # Normalize shares that have 0 owed_share
        for share_dict in shares_list:
            if share_dict.get("owed_share", 0) == 0:
                share_dict["owed_share"] = expense.amount / total_shares if total_shares > 0 else 0
    expense_dict["created_at"] = datetime.utcnow()
    if not expense_dict.get("date"):
        expense_dict["date"] = datetime.utcnow()
    
    result = await db.expenses.insert_one(expense_dict)
    created_expense = await db.expenses.find_one({"_id": result.inserted_id})
    created_expense["_id"] = str(created_expense["_id"])
    
    return Expense(**created_expense)


@router.get("/", response_model=List[Expense])
async def get_expenses(
    request: Request,
    group_id: str = None,
    skip: int = 0,
    limit: int = 100
):
    """Get all expenses, optionally filtered by group"""
    db = request.app.state.db
    query = {}
    if group_id:
        if not ObjectId.is_valid(group_id):
            raise HTTPException(status_code=400, detail="Invalid group ID")
        query["group_id"] = group_id
    
    cursor = db.expenses.find(query).skip(skip).limit(limit).sort("created_at", -1)
    expenses = []
    async for expense in cursor:
        expense["_id"] = str(expense["_id"])
        expenses.append(Expense(**expense))
    return expenses


@router.get("/{expense_id}", response_model=Expense)
async def get_expense(expense_id: str, request: Request):
    """Get a specific expense by ID"""
    db = request.app.state.db
    if not ObjectId.is_valid(expense_id):
        raise HTTPException(status_code=400, detail="Invalid expense ID")
    
    expense = await db.expenses.find_one({"_id": ObjectId(expense_id)})
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    expense["_id"] = str(expense["_id"])
    return Expense(**expense)


@router.put("/{expense_id}", response_model=Expense)
async def update_expense(expense_id: str, expense: ExpenseCreate, request: Request):
    """Update an expense"""
    db = request.app.state.db
    if not ObjectId.is_valid(expense_id):
        raise HTTPException(status_code=400, detail="Invalid expense ID")
    
    # Validate group exists
    if not ObjectId.is_valid(expense.group_id):
        raise HTTPException(status_code=400, detail="Invalid group ID")
    
    group = await db.groups.find_one({"_id": ObjectId(expense.group_id)})
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    
    expense_dict = expense.dict()
    expense_dict["shares"] = [share.dict() for share in expense.shares]
    
    result = await db.expenses.update_one(
        {"_id": ObjectId(expense_id)},
        {"$set": expense_dict}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    updated_expense = await db.expenses.find_one({"_id": ObjectId(expense_id)})
    updated_expense["_id"] = str(updated_expense["_id"])
    return Expense(**updated_expense)


@router.delete("/{expense_id}")
async def delete_expense(expense_id: str, request: Request):
    """Delete an expense"""
    db = request.app.state.db
    if not ObjectId.is_valid(expense_id):
        raise HTTPException(status_code=400, detail="Invalid expense ID")
    
    result = await db.expenses.delete_one({"_id": ObjectId(expense_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    return {"message": "Expense deleted successfully"}

