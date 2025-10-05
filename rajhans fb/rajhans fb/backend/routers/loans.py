from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional, List
from bson import ObjectId
import datetime

router = APIRouter(
    prefix="/loans",
    tags=["Loans"]
)

# ---------- Models ----------
class Loan(BaseModel):
    customerId: str = Field(..., description="Customer's MongoDB ObjectId as string")
    amount: float
    tenure: int = Field(..., description="Tenure in months")
    rate: float = Field(..., description="Interest rate (%)")
    status: Optional[str] = "active"

class LoanUpdate(BaseModel):
    amount: Optional[float] = None
    tenure: Optional[int] = None
    rate: Optional[float] = None
    status: Optional[str] = None

# ---------- Helpers ----------
def serialize_loan(loan: dict) -> dict:
    return {
        "id": str(loan["_id"]),
        "customerId": str(loan["customerId"]),
        "amount": loan["amount"],
        "tenure": loan["tenure"],
        "rate": loan["rate"],
        "status": loan.get("status", "active")
    }

# ---------- Routes ----------
@router.get("/", response_model=List[dict])
async def get_loans(request: Request):
    collection = request.app.state.db["loans"]
    loans = await collection.find().to_list(length=None)
    return [serialize_loan(l) for l in loans]

@router.post("/", response_model=dict)
async def add_loan(loan: Loan, request: Request):
    collection = request.app.state.db["loans"]
    loan_data = loan.dict()
    if not ObjectId.is_valid(loan_data["customerId"]):
        raise HTTPException(status_code=400, detail="Invalid customerId format")
    loan_data["customerId"] = ObjectId(loan_data["customerId"])
    loan_data["createdAt"] = datetime.datetime.now().isoformat()
    result = await collection.insert_one(loan_data)
    return {"id": str(result.inserted_id), "message": "Loan created successfully"}

@router.get("/{loan_id}", response_model=dict)
async def get_loan(loan_id: str, request: Request):
    collection = request.app.state.db["loans"]
    if not ObjectId.is_valid(loan_id):
        raise HTTPException(status_code=400, detail="Invalid loan ID")
    loan = await collection.find_one({"_id": ObjectId(loan_id)})
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    return serialize_loan(loan)

@router.put("/{loan_id}", response_model=dict)
async def update_loan(loan_id: str, update_data: LoanUpdate, request: Request):
    collection = request.app.state.db["loans"]
    if not ObjectId.is_valid(loan_id):
        raise HTTPException(status_code=400, detail="Invalid loan ID")
    update_dict = {k: v for k, v in update_data.dict().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=400, detail="No fields provided for update")
    result = await collection.update_one({"_id": ObjectId(loan_id)}, {"$set": update_dict})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Loan not found")
    return {"message": "Loan updated successfully"}

@router.delete("/{loan_id}", response_model=dict)
async def delete_loan(loan_id: str, request: Request):
    collection = request.app.state.db["loans"]
    if not ObjectId.is_valid(loan_id):
        raise HTTPException(status_code=400, detail="Invalid loan ID")
    result = await collection.delete_one({"_id": ObjectId(loan_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Loan not found")
    return {"message": "Loan deleted successfully"}
