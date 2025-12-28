from typing import List, Dict
from collections import defaultdict
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import Expense, Debt, SimplifiedDebt


def calculate_debts_from_expenses(expenses: List[Expense]) -> List[Debt]:
    """
    Calculate debts from expenses.
    Returns a list of all debts (may have redundant paths).
    """
    debts = []
    
    for expense in expenses:
        paid_by = expense.paid_by
        total_amount = expense.amount
        
        # Calculate total owed shares
        total_owed = sum(share.owed_share for share in expense.shares)
        if total_owed == 0:
            continue
        
        # For each share, create a debt entry
        for share in expense.shares:
            if share.user_id == paid_by:
                continue  # Person who paid doesn't owe themselves
            
            owed_amount = share.owed_share
            if owed_amount > 0:
                debts.append(Debt(
                    from_user_id=share.user_id,
                    to_user_id=paid_by,
                    amount=owed_amount,
                    group_id=expense.group_id
                ))
    
    return debts


def simplify_debts(debts: List[Debt]) -> List[SimplifiedDebt]:
    """
    Simplify debt graph by minimizing the number of transactions.
    Uses a greedy approach to consolidate debts.
    """
    # Create a balance map: positive means owes, negative means is owed
    balances: Dict[str, Dict[str, float]] = defaultdict(lambda: defaultdict(float))
    group_ids = set()
    
    for debt in debts:
        balances[debt.from_user_id][debt.to_user_id] += debt.amount
        if debt.group_id:
            group_ids.add(debt.group_id)
    
    # Simplify debts within each group (if group_id exists) or globally
    simplified = []
    
    if group_ids:
        # Simplify per group
        for group_id in group_ids:
            group_balances = defaultdict(float)
            for debt in debts:
                if debt.group_id == group_id:
                    group_balances[debt.from_user_id] += debt.amount
                    group_balances[debt.to_user_id] -= debt.amount
            
            group_simplified = _simplify_balances(group_balances, group_id)
            simplified.extend(group_simplified)
    else:
        # Simplify globally
        global_balances = defaultdict(float)
        for debt in debts:
            global_balances[debt.from_user_id] += debt.amount
            global_balances[debt.to_user_id] -= debt.amount
        
        simplified = _simplify_balances(global_balances, None)
    
    return simplified


def _simplify_balances(balances: Dict[str, float], group_id: str = None) -> List[SimplifiedDebt]:
    """
    Simplify balances using a greedy algorithm.
    """
    # Separate creditors (positive balance) and debtors (negative balance)
    creditors = [(user_id, amount) for user_id, amount in balances.items() if amount > 0.01]
    debtors = [(user_id, -amount) for user_id, amount in balances.items() if amount < -0.01]
    
    creditors.sort(key=lambda x: x[1], reverse=True)
    debtors.sort(key=lambda x: x[1], reverse=True)
    
    simplified = []
    creditor_idx = 0
    debtor_idx = 0
    
    while creditor_idx < len(creditors) and debtor_idx < len(debtors):
        creditor_id, creditor_amount = creditors[creditor_idx]
        debtor_id, debtor_amount = debtors[debtor_idx]
        
        if creditor_amount < 0.01:
            creditor_idx += 1
            continue
        if debtor_amount < 0.01:
            debtor_idx += 1
            continue
        
        # Settle the minimum amount
        settle_amount = min(creditor_amount, debtor_amount)
        
        simplified.append(SimplifiedDebt(
            from_user=debtor_id,
            to_user=creditor_id,
            amount=round(settle_amount, 2),
            group_id=group_id
        ))
        
        # Update balances
        creditors[creditor_idx] = (creditor_id, creditor_amount - settle_amount)
        debtors[debtor_idx] = (debtor_id, debtor_amount - settle_amount)
        
        if creditors[creditor_idx][1] < 0.01:
            creditor_idx += 1
        if debtors[debtor_idx][1] < 0.01:
            debtor_idx += 1
    
    return simplified

