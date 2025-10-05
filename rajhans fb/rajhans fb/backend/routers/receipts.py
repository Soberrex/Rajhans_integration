from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional, List
from bson import ObjectId
import datetime

router = APIRouter(
    prefix="/receipts",
    tags=["Receipts"]
)

# ---------- Models ----------
class ReceiptCreate(BaseModel):
    customerId: str = Field(..., description="MongoDB ObjectId as string")
    amount: float = Field(..., gt=0, description="Amount must be positive")
    mode: Optional[str] = "cash"
    date: Optional[str] = None  # Server will fill if not provided

class ReceiptUpdate(BaseModel):
    customerId: Optional[str] = None
    amount: Optional[float] = None
    mode: Optional[str] = None
    date: Optional[str] = None

# ---------- Helper ----------
def serialize_receipt(receipt: dict) -> dict:
    return {
        "id": str(receipt["_id"]),
        "customerId": str(receipt["customerId"]) if isinstance(receipt["customerId"], ObjectId) else receipt["customerId"],
        "amount": receipt["amount"],
        "mode": receipt.get("mode", "cash"),
        "date": receipt.get("date", "")
    }

# ---------- Routes ----------
@router.get("/", response_model=List[dict])
async def get_receipts(request: Request):
    collection = request.app.state.db["receipts"]
    receipts = await collection.find().to_list(length=None)
    return [serialize_receipt(r) for r in receipts]

@router.post("/", response_model=dict)
async def add_receipt(receipt: ReceiptCreate, request: Request):
    collection = request.app.state.db["receipts"]
    receipt_data = receipt.dict()
    
    # Default date
    if not receipt_data.get("date"):
        receipt_data["date"] = datetime.datetime.now().isoformat()
    
    # Validate customerId
    if not ObjectId.is_valid(receipt_data["customerId"]):
        raise HTTPException(status_code=400, detail="Invalid customerId format")
    receipt_data["customerId"] = ObjectId(receipt_data["customerId"])

    result = await collection.insert_one(receipt_data)
    return {"id": str(result.inserted_id), "message": "Receipt created successfully"}

@router.get("/{receipt_id}", response_model=dict)
async def get_receipt(receipt_id: str, request: Request):
    collection = request.app.state.db["receipts"]
    if not ObjectId.is_valid(receipt_id):
        raise HTTPException(status_code=400, detail="Invalid receipt ID")
    receipt = await collection.find_one({"_id": ObjectId(receipt_id)})
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
    return serialize_receipt(receipt)

@router.put("/{receipt_id}", response_model=dict)
async def update_receipt(receipt_id: str, update_data: ReceiptUpdate, request: Request):
    collection = request.app.state.db["receipts"]
    if not ObjectId.is_valid(receipt_id):
        raise HTTPException(status_code=400, detail="Invalid receipt ID")
    
    update_fields = {k: v for k, v in update_data.dict().items() if v is not None}

    if "customerId" in update_fields:
        if not ObjectId.is_valid(update_fields["customerId"]):
            raise HTTPException(status_code=400, detail="Invalid customerId format")
        update_fields["customerId"] = ObjectId(update_fields["customerId"])
    
    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    result = await collection.update_one({"_id": ObjectId(receipt_id)}, {"$set": update_fields})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Receipt not found")

    return {"message": "Receipt updated successfully", "modified_count": result.modified_count}

@router.delete("/{receipt_id}", response_model=dict)
async def delete_receipt(receipt_id: str, request: Request):
    collection = request.app.state.db["receipts"]
    if not ObjectId.is_valid(receipt_id):
        raise HTTPException(status_code=400, detail="Invalid receipt ID")
    
    result = await collection.delete_one({"_id": ObjectId(receipt_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Receipt not found")
    
    return {"message": "Receipt deleted successfully"}
