from fastapi import APIRouter, Request

router = APIRouter(prefix="/api")


@router.get("/loan-accounts")
async def get_loan_accounts(request: Request):
    """Compatibility endpoint: return lightweight loan account list expected by frontend.

    Returns a list of objects with fields commonly used by the frontend.
    """
    db = request.app.state.db
    if db is None:
        return []

    # Projection to avoid sending full documents
    cursor = db["loans"].find({}, {"_id": 1, "loanAcNo": 1, "amount": 1, "tenure": 1, "status": 1, "customerId": 1})
    loans = await cursor.to_list(length=1000)

    out = []
    for l in loans:
        out.append({
            "id": str(l.get("_id")),
            "loanAcNo": l.get("loanAcNo") or str(l.get("_id")),
            "amount": l.get("amount", 0),
            "tenure": l.get("tenure"),
            "status": l.get("status", "active"),
            "customerId": str(l.get("customerId")) if l.get("customerId") else None,
        })

    return out



@router.get("/customers/search")
async def compat_search_customers(request: Request, name: str | None = None):
    """Compatibility route for frontend: /api/customers/search?name=..."""
    db = request.app.state.db
    if db is None:
        return []

    # Treat empty string as missing — frontend sometimes calls `?name=`.
    if name is None or (isinstance(name, str) and name.strip() == ""):
        return []

    cursor = db["customers"].find({"name": {"$regex": name, "$options": "i"}})
    docs = await cursor.to_list(50)
    out = []
    for c in docs:
        out.append({
            "id": str(c.get("_id")),
            "name": c.get("name", ""),
            "phone": c.get("phone", ""),
            "email": c.get("email", ""),
            "address": c.get("address", "")
        })
    return out
