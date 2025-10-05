from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from bson import ObjectId

router = APIRouter(
    prefix="/dealers",
    tags=["Dealers"]
)

# ---------- Models ----------
class DealerBase(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    location: Optional[str] = None

class DealerUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    location: Optional[str] = None

# ---------- Helpers ----------
def serialize_dealer(dealer: dict) -> dict:
    return {
        "id": str(dealer["_id"]),
        "name": dealer.get("name"),
        "phone": dealer.get("phone"),
        "email": dealer.get("email"),
        "location": dealer.get("location")
    }

# ---------- Routes ----------
@router.get("/", response_model=List[dict])
async def get_dealers(request: Request):
    collection = request.app.state.db["dealers"]
    dealers = await collection.find().to_list(length=None)
    return [serialize_dealer(d) for d in dealers]

@router.post("/", response_model=dict)
async def add_dealer(dealer: DealerBase, request: Request):
    collection = request.app.state.db["dealers"]
    result = await collection.insert_one(dealer.dict())
    return {"id": str(result.inserted_id), "message": "Dealer created successfully"}

@router.get("/{dealer_id}", response_model=dict)
async def get_dealer(dealer_id: str, request: Request):
    collection = request.app.state.db["dealers"]
    if not ObjectId.is_valid(dealer_id):
        raise HTTPException(status_code=400, detail="Invalid dealer ID")
    dealer = await collection.find_one({"_id": ObjectId(dealer_id)})
    if not dealer:
        raise HTTPException(status_code=404, detail="Dealer not found")
    return serialize_dealer(dealer)

@router.put("/{dealer_id}", response_model=dict)
async def update_dealer(dealer_id: str, update_data: DealerUpdate, request: Request):
    collection = request.app.state.db["dealers"]
    if not ObjectId.is_valid(dealer_id):
        raise HTTPException(status_code=400, detail="Invalid dealer ID")
    update_dict = {k: v for k, v in update_data.dict().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = await collection.update_one({"_id": ObjectId(dealer_id)}, {"$set": update_dict})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Dealer not found")
    return {"message": "Dealer updated successfully"}

@router.delete("/{dealer_id}", response_model=dict)
async def delete_dealer(dealer_id: str, request: Request):
    collection = request.app.state.db["dealers"]
    if not ObjectId.is_valid(dealer_id):
        raise HTTPException(status_code=400, detail="Invalid dealer ID")
    result = await collection.delete_one({"_id": ObjectId(dealer_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Dealer not found")
    return {"message": "Dealer deleted successfully"}
