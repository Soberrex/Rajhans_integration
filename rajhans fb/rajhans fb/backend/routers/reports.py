from fastapi import APIRouter, HTTPException, Request

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)

@router.get("/")
async def get_reports(request: Request):
    db = request.app.state.db
    try:
        total_customers = await db["customers"].count_documents({})
        total_loans = await db["loans"].count_documents({})

        # Total collected (credit transactions)
        pipeline_collected = [
            {"$match": {"type": "credit"}},
            {"$group": {"_id": None, "total": {"$sum": "$amount"}}}
        ]
        collected_cursor = db["transactions"].aggregate(pipeline_collected)
        total_collected_result = await collected_cursor.to_list(length=1)
        total_collected = total_collected_result[0]["total"] if total_collected_result else 0

        # Total pending loan balance (active loans)
        pipeline_pending = [
            {"$match": {"status": "active"}},
            {"$group": {"_id": None, "total": {"$sum": "$amount"}}}
        ]
        pending_cursor = db["loans"].aggregate(pipeline_pending)
        total_pending_result = await pending_cursor.to_list(length=1)
        total_pending = total_pending_result[0]["total"] if total_pending_result else 0

        return {
            "totalCustomers": total_customers,
            "totalLoans": total_loans,
            "totalCollected": round(total_collected, 2),
            "totalPending": round(total_pending, 2)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating reports: {str(e)}")


@router.get("/loans/status")
async def loan_status_report(request: Request):
    db = request.app.state.db
    try:
        pipeline = [{"$group": {"_id": "$status", "count": {"$sum": 1}}}]
        cursor = db["loans"].aggregate(pipeline)
        results = await cursor.to_list(length=None)
        return {r["_id"]: r["count"] for r in results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating loan status report: {str(e)}")


@router.get("/transactions/summary")
async def transactions_summary(request: Request):
    db = request.app.state.db
    try:
        pipeline = [{"$group": {"_id": "$type", "total": {"$sum": "$amount"}}}]
        cursor = db["transactions"].aggregate(pipeline)
        results = await cursor.to_list(length=None)
        return {r["_id"]: round(r["total"], 2) for r in results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating transaction summary: {str(e)}")
