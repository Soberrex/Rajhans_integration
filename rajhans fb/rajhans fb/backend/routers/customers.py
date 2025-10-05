from fastapi import APIRouter, HTTPException, Request, Query
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from bson import ObjectId

router = APIRouter(prefix="/customers", tags=["Customers"])


# ------------------------
# Models
# ------------------------
class Customer(BaseModel):
    # Omit 'id' for POST/PUT, it's added by MongoDB/Serialization
    name: str
    phone: str
    email: Optional[EmailStr] = None
    address: Optional[str] = None


class UpdateCustomer(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None


# ------------------------
# Helpers
# ------------------------
def serialize_customer(customer) -> dict:
    """Convert MongoDB document to JSON-serializable dict"""
    return {
        "id": str(customer["_id"]),  # Use 'id' for the frontend
        "name": customer.get("name", ""),
        "phone": customer.get("phone", ""),
        "email": customer.get("email", ""),
        "address": customer.get("address", "")
    }


# ------------------------
# Routes
# ------------------------
@router.get("/", response_model=List[dict])
async def get_customers(request: Request):
    """Fetch all customers"""
    db = request.app.state.db
    if db is None:
        raise HTTPException(status_code=503, detail="DB not initialized")

    customers = await db["customers"].find().to_list(100)
    return [serialize_customer(c) for c in customers]


@router.post("/", response_model=dict)  # Response model is the success message/id
async def add_customer(request: Request, customer: Customer):
    """Add a new customer"""
    db = request.app.state.db
    if db is None:
        raise HTTPException(status_code=503, detail="DB not initialized")

    result = await db["customers"].insert_one(customer.dict())
    return {"id": str(result.inserted_id), "message": "Customer added successfully"}


@router.get("/{customer_id}", response_model=dict)
async def get_customer(customer_id: str, request: Request):
    """Fetch a single customer by ID"""
    db = request.app.state.db
    if db is None:
        raise HTTPException(status_code=503, detail="DB not initialized")

    try:
        customer = await db["customers"].find_one({"_id": ObjectId(customer_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid customer ID format")
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return serialize_customer(customer)


@router.put("/{customer_id}", response_model=dict)
async def update_customer(customer_id: str, update_data: UpdateCustomer, request: Request):
    """Update a customer's details"""
    db = request.app.state.db
    if db is None:
        raise HTTPException(status_code=503, detail="DB not initialized")

    # Filter out None values to prevent setting fields to null/None
    update_fields = {k: v for k, v in update_data.dict().items() if v is not None}
    if not update_fields:
        return {"message": "No fields to update"}

    try:
        result = await db["customers"].update_one(
            {"_id": ObjectId(customer_id)},
            {"$set": update_fields}
        )
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid customer ID format")

    if result.modified_count == 0:
        # Check if the ID exists but no modification happened
        if await db["customers"].find_one({"_id": ObjectId(customer_id)}):
            return {"message": "Customer found, but no changes were made"}
        else:
            raise HTTPException(status_code=404, detail="Customer not found")

    return {"message": "Customer updated successfully"}


@router.delete("/{customer_id}", response_model=dict)
async def delete_customer(customer_id: str, request: Request):
    """Delete a customer"""
    db = request.app.state.db
    if db is None:
        raise HTTPException(status_code=503, detail="DB not initialized")

    try:
        result = await db["customers"].delete_one({"_id": ObjectId(customer_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid customer ID format")
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"message": "Customer deleted successfully"}


@router.get("/search")
async def search_customers(request: Request, name: Optional[str] = Query(None)):
    """Search customers by name. If `name` is missing or empty, return empty list (200)."""
    db = request.app.state.db
    if db is None:
        raise HTTPException(status_code=503, detail="DB not initialized")

    # Treat empty string as missing — frontend sometimes calls `?name=`.
    if name is None or (isinstance(name, str) and name.strip() == ""):
        return []

    cursor = db["customers"].find({"name": {"$regex": name, "$options": "i"}})
    results = await cursor.to_list(50)
    return [serialize_customer(c) for c in results]