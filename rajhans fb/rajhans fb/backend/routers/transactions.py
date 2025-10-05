from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional, List
from bson import ObjectId
import datetime

router = APIRouter(prefix="/transactions", tags=["Transactions"])

class TransactionBase(BaseModel):
    customerId: str
    loanId: Optional[str] = None
    amount: float
    type: str = Field(..., pattern="^(credit|debit)$", description="Transaction type: credit or debit")
    date: Optional[str] = None
    remarks: Optional[str] = None

class TransactionUpdate(BaseModel):
    customerId: Optional[str] = None
    loanId: Optional[str] = None
    amount: Optional[float] = None
    type: Optional[str] = Field(None, pattern="^(credit|debit)$")
    date: Optional[str] = None
    remarks: Optional[str] = None

def serialize_transaction(txn) -> dict:
    return {
        "id": str(txn["_id"]),
        "customerId": str(txn.get("customerId", "")),
        "loanId": str(txn.get("loanId", "")),
        "amount": txn.get("amount", 0),
        "type": txn.get("type", ""),
        "date": txn.get("date", ""),
        "remarks": txn.get("remarks", "")
    }

@router.get("/", response_model=List[dict])
async def get_transactions(request: Request):
    collection = request.app.state.db["transactions"]
    txns = await collection.find().to_list(length=None)
    return [serialize_transaction(t) for t in txns]

@router.post("/", response_model=dict)
async def add_transaction(txn: TransactionBase, request: Request):
    collection = request.app.state.db["transactions"]
    data = txn.model_dump()
    data["customerId"] = ObjectId(data["customerId"])
    if data.get("loanId"):
        data["loanId"] = ObjectId(data["loanId"])
    if not data.get("date"):
        data["date"] = datetime.datetime.now().isoformat()
    result = await collection.insert_one(data)
    return {"id": str(result.inserted_id), "message": "Transaction created successfully"}

@router.put("/{txn_id}", response_model=dict)
async def update_transaction(txn_id: str, update: TransactionUpdate, request: Request):
    collection = request.app.state.db["transactions"]
    update_fields = {k: v for k, v in update.model_dump().items() if v is not None}
    if "customerId" in update_fields:
        update_fields["customerId"] = ObjectId(update_fields["customerId"])
    if "loanId" in update_fields:
        update_fields["loanId"] = ObjectId(update_fields["loanId"])
    result = await collection.update_one({"_id": ObjectId(txn_id)}, {"$set": update_fields})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"message": "Transaction updated successfully", "modified_count": result.modified_count}

@router.delete("/{txn_id}", response_model=dict)
async def delete_transaction(txn_id: str, request: Request):
    collection = request.app.state.db["transactions"]
    result = await collection.delete_one({"_id": ObjectId(txn_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"message": "Transaction deleted successfully"}
