from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from database import db
from bson import ObjectId

router = APIRouter(prefix="/guarantors", tags=["Guarantors"])

# Access the correct collection
collection = db["guarantors"]

# ---------- Pydantic Models ----------
class Address(BaseModel):
    addressLine1: str
    addressLine2: str | None = None
    city: str
    pinCode: str

# Model for POST (All required fields present)
class GuarantorCreate(BaseModel):
    guarantorId: str
    entryDate: str
    customertype: str
    title: str | None = None
    guarantorName: str
    fatherName: str
    motherName: str
    dateOfBirth: str
    mobile: str
    alternateMobile: str | None = None
    email: EmailStr
    vehicleregno: str | None = None
    presentAddress: Address
    permanentAddress: Address
    officeAddress: Address
    photoUrl: str | None = None

# Model for PUT (All fields optional for partial update)
class GuarantorUpdate(BaseModel):
    guarantorId: str | None = None
    entryDate: str | None = None
    customertype: str | None = None
    title: str | None = None
    guarantorName: str | None = None
    fatherName: str | None = None
    motherName: str | None = None
    dateOfBirth: str | None = None
    mobile: str | None = None
    alternateMobile: str | None = None
    email: EmailStr | None = None
    vehicleregno: str | None = None
    presentAddress: Address | None = None
    permanentAddress: Address | None = None
    officeAddress: Address | None = None
    photoUrl: str | None = None

# ---------- Helper Function ----------
def serialize_guarantor(guarantor) -> dict:
    """Convert MongoDB document to JSON-serializable dict, moving _id to id"""
    guarantor["_id"] = str(guarantor["_id"])
    # You might want to rename _id to id for frontend consistency:
    # guarantor["id"] = guarantor.pop("_id") 
    return guarantor

# ---------- Routes ----------

@router.post("/", response_model=dict)
async def create_guarantor(guarantor: GuarantorCreate):
    """Create a new guarantor record"""
    try:
        # Pydantic model dict() handles nested models correctly for MongoDB
        result = collection.insert_one(guarantor.dict())
        return {"_id": str(result.inserted_id), **guarantor.dict()}
    except Exception as e:
        # Use 400 for bad requests/validation issues, 500 for server errors
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/", response_model=List[dict])
async def get_all_guarantors():
    """Fetch all guarantor records"""
    guarantors = list(collection.find())
    return [serialize_guarantor(doc) for doc in guarantors]

@router.get("/{guarantor_id}", response_model=dict)
async def get_guarantor(guarantor_id: str):
    """Fetch a single guarantor by ID"""
    try:
        doc = collection.find_one({"_id": ObjectId(guarantor_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid guarantor ID format")

    if not doc:
        raise HTTPException(status_code=404, detail="Guarantor not found")
        
    return serialize_guarantor(doc)

@router.put("/{guarantor_id}", response_model=dict)
async def update_guarantor(guarantor_id: str, update_data: GuarantorUpdate):
    """Update an existing guarantor record"""
    # Filter out None values from the Pydantic model for partial updates
    update_fields = {k: v for k, v in update_data.dict(exclude_none=True).items()}
    
    if not update_fields:
        return {"message": "No fields provided for update"}
        
    try:
        result = collection.update_one(
            {"_id": ObjectId(guarantor_id)}, 
            {"$set": update_fields}
        )
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid guarantor ID format")
        
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Guarantor not found")
        
    return {"message": "Guarantor updated successfully", "modified_count": result.modified_count}

@router.delete("/{guarantor_id}", response_model=dict)
async def delete_guarantor(guarantor_id: str):
    """Delete a guarantor record by ID"""
    try:
        result = collection.delete_one({"_id": ObjectId(guarantor_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid guarantor ID format")
        
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Guarantor not found")
        
    return {"message": "Guarantor deleted successfully"}