# routers/coborrower.py
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional
from bson import ObjectId

router = APIRouter(prefix="/coborrowers", tags=["Coborrowers"])

# ---------- Pydantic Model ----------
class Address(BaseModel):
    addressLine1: Optional[str] = None
    addressLine2: Optional[str] = None
    city: Optional[str] = None
    pinCode: Optional[str] = None

class CoborrowerBase(BaseModel):
    coborrowerId: Optional[str] = None
    entryDate: Optional[str] = None
    customertype: Optional[str] = None
    title: Optional[str] = None
    customerName: str
    fatherName: Optional[str] = None
    motherName: Optional[str] = None
    dateOfBirth: Optional[str] = None
    mobile: Optional[str] = None
    alternateMobile: Optional[str] = None
    email: Optional[EmailStr] = None
    vehicleregno: Optional[str] = None
    presentAddress: Address
    permanentAddress: Address
    officeAddress: Address



# ---------- Create Coborrower ----------
@router.post("/")
async def create_coborrower(request: Request, payload: CoborrowerBase):
    db = request.app.state.db
    result = await db["coborrowers"].insert_one(payload.dict())
    return {"message": "Coborrower created", "id": str(result.inserted_id)}


# ---------- Get All Coborrowers ----------
@router.get("/")
async def get_coborrowers(request: Request):
    db = request.app.state.db
    data = await db["coborrowers"].find().to_list(100)
    # Convert ObjectId → string for frontend
    for item in data:
        item["_id"] = str(item["_id"])
    return data


# ---------- Get Coborrower by ID ----------
@router.get("/{coborrower_id}")
async def get_coborrower(request: Request, coborrower_id: str):
    db = request.app.state.db
    try:
        obj_id = ObjectId(coborrower_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ID format")

    data = await db["coborrowers"].find_one({"_id": obj_id})
    if not data:
        raise HTTPException(status_code=404, detail="Coborrower not found")

    data["_id"] = str(data["_id"])
    return data


# ---------- Update Coborrower ----------
@router.put("/{coborrower_id}")
async def update_coborrower(request: Request, coborrower_id: str, payload: CoborrowerBase):
    db = request.app.state.db
    try:
        obj_id = ObjectId(coborrower_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ID format")

    result = await db["coborrowers"].update_one({"_id": obj_id}, {"$set": payload.dict()})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Coborrower not found")

    return {"message": "Coborrower updated"}


# ---------- Delete Coborrower ----------
@router.delete("/{coborrower_id}")
async def delete_coborrower(request: Request, coborrower_id: str):
    db = request.app.state.db
    try:
        obj_id = ObjectId(coborrower_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid ID format")

    result = await db["coborrowers"].delete_one({"_id": obj_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Coborrower not found")

    return {"message": "Coborrower deleted"}
