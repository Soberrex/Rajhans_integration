from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

router = APIRouter()

@router.get("/")
async def root_status():
    """
    Provides a simple status check for the API root.
    This endpoint is typically not used directly by a static frontend Home component,
    but serves as the main entry point for API health checks.
    """
    return JSONResponse(content={
        "message": "Welcome to the Rajhans Dashboard API!",
        "status": "online",
        "documentation": "/docs"
    })