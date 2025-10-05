from fastapi import APIRouter, Query, HTTPException, status, Request
from pydantic import BaseModel
from bson import ObjectId
# Do not import `db` at module import time. Use `request.app.state.db` inside
# request handlers so the DB is available from the application's lifespan.

router = APIRouter()

# ----------------------------
# MODELS
# ----------------------------
# Add a custom ID field for the response model
class EmiRecordBase(BaseModel):
    loanAcNo: str
    date: str
    amount: float
    status: str = "Paid"

class EmiRecordInDB(EmiRecordBase):
    id: str | None = None  # Use 'id' for frontend keying

# ----------------------------
# POST: Add new EMI record (Create)
# ----------------------------
@router.post("/emihistory", status_code=status.HTTP_201_CREATED)
async def add_emi_record(request: Request, record: EmiRecordBase):
    db = request.app.state.db
    if db is None:
        raise HTTPException(status_code=503, detail="DB not initialized")

    doc = record.dict()
    # MongoDB's Motor driver handles the insertion
    result = await db["emihistory"].insert_one(doc)

    return str(result.inserted_id)

# ----------------------------
# GET: All EMI records (List)
# ----------------------------
@router.get("/emihistory", response_model=list[EmiRecordInDB])
async def list_emi_records(request: Request, loanAcNo: str | None = None):
    """List EMI records. If loanAcNo query param is provided, filter by it."""
    db = request.app.state.db
    if db is None:
        raise HTTPException(status_code=503, detail="DB not initialized")

    query = {}
    if loanAcNo:
        query = {"loanAcNo": loanAcNo}

    emi_records = await db["emihistory"].find(query).to_list(100)

    # Convert ObjectId to string and map to 'id' for Pydantic/frontend
    records_out = []
    for emi in emi_records:
        records_out.append(EmiRecordInDB(
            id=str(emi["_id"]),
            loanAcNo=emi.get("loanAcNo", "N/A"),
            date=emi.get("date", "N/A"),
            amount=emi.get("amount", 0.0),
            status=emi.get("status", "Paid")
        ))

    return records_out

# ----------------------------
# DELETE: Delete EMI record by ID (Delete)
# ----------------------------
@router.delete("/emihistory/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_emi_record(request: Request, id: str):
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="Invalid ID format")
    db = request.app.state.db
    if db is None:
        raise HTTPException(status_code=503, detail="DB not initialized")

    result = await db["emihistory"].delete_one({"_id": ObjectId(id)})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="EMI record not found")
    
    # No content (204) is standard for successful deletion

# ----------------------------
# Existing routes (No changes, but included for completeness)
# ----------------------------

# NOTE: /loans and /customers/search are implemented in their respective
# routers (`loans.py` and `customers.py`). Keeping duplicated handlers here
# caused route collisions and validation errors; they were removed.

@router.get("/emihistory/{loanAcNo}")
async def get_emi_history_by_loan(request: Request, loanAcNo: str):
    db = request.app.state.db
    if db is None:
        raise HTTPException(status_code=503, detail="DB not initialized")

    # This remains as your original search by loanAcNo
    emi_records = await db["emihistory"].find({"loanAcNo": loanAcNo}).to_list(100)
    if not emi_records:
        raise HTTPException(status_code=404, detail="No EMI history found")

    history = []
    for emi in emi_records:
        history.append({
            "date": emi.get("date"),
            "amount": emi.get("amount"),
            "status": emi.get("status", "Paid"),
        })

    return history
