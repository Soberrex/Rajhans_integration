from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

# --- Routers ---
from routers import (
    agents, customers, dealers, emi, loans, receipts, reports,
    transactions, uploads, coborrower, gurantors, home
)
from routers import compat

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "rajhans_db")

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        app.state.mongo_client = AsyncIOMotorClient(MONGO_URI)
        app.state.db = app.state.mongo_client[DB_NAME]
        await app.state.db.command("ping")
        print("✅ MongoDB connection established!")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        app.state.mongo_client = None
        app.state.db = None
    yield
    if hasattr(app.state, 'mongo_client') and app.state.mongo_client:
        app.state.mongo_client.close()
        print("🔌 MongoDB connection closed.")

app = FastAPI(title="Rajhans Motors API (Integrated)", lifespan=lifespan)

# CORS
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:8080",
    "https://rajhans-dashboard-final.vercel.app"
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(home.router, prefix="/api")
app.include_router(agents.router, prefix="/api")
app.include_router(compat.router)
app.include_router(customers.router, prefix="/api")
app.include_router(dealers.router, prefix="/api")
app.include_router(emi.router, prefix="/api")
app.include_router(loans.router, prefix="/api")
app.include_router(receipts.router, prefix="/api")
app.include_router(reports.router, prefix="/api")
app.include_router(transactions.router, prefix="/api")
app.include_router(uploads.router, prefix="/api")
app.include_router(coborrower.router, prefix="/api")
app.include_router(gurantors.router, prefix="/api")

# Health & DB check
@app.get("/health")
async def health():
    return {"status": "healthy", "service": "Rajhans Motors API"}

@app.get("/api/db-check")
async def db_check(request: Request):
    db = request.app.state.db
    if db is None:
        return JSONResponse(status_code=503, content={"status": "error", "message": "DB not initialized"})
    try:
        result = await db.command("ping")
        return {"status": "success", "message": "MongoDB is connected", "result": result}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status":"error","message":str(e)})

# Serve SPA
spa_path = os.path.join(os.path.dirname(__file__), "assets", "spa")
print(f"spa_path: {spa_path}, exists: {os.path.isdir(spa_path)}")
if os.path.isdir(spa_path):
    app.mount("/assets", StaticFiles(directory=os.path.join(spa_path, "assets"), html=False), name="spa_assets")
    @app.get("/")
    async def serve_root():
        return FileResponse(os.path.join(spa_path, "index.html"))

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        if full_path.startswith("api/") or full_path.startswith("health"):
            return JSONResponse(status_code=404, content={"detail": "Not Found"})
        file_path = os.path.join(spa_path, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(spa_path, "index.html"))
else:
    @app.get("/")
    async def root():
        return {"message": "Backend is running 🚀 Rajhans Motors API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", 8000)), reload=True)
