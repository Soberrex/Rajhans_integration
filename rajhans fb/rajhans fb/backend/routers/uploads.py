from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from fastapi.responses import JSONResponse
import os
import shutil
import datetime
from bson import ObjectId

router = APIRouter(
    prefix="/uploads",
    tags=["Uploads"]
)

UPLOAD_DIR = "assets/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ---------- Helpers ----------
async def save_file(file: UploadFile, path: str):
    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

# ---------- Routes ----------
@router.post("/")
async def upload_file(request: Request, file: UploadFile = File(...)):
    filename = os.path.basename(file.filename)
    if '..' in filename or os.path.isabs(filename):
        raise HTTPException(status_code=400, detail="Invalid filename")

    file_path = os.path.join(UPLOAD_DIR, filename)

    try:
        await save_file(file, file_path)

        # Optional: Log in MongoDB
        db = request.app.state.db
        upload_doc = {
            "filename": filename,
            "path": file_path,
            "uploaded_at": datetime.datetime.now().isoformat()
        }
        result = await db["uploads"].insert_one(upload_doc)

        return {"id": str(result.inserted_id), "filename": filename, "path": file_path, "message": "File uploaded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


@router.get("/")
async def list_uploaded_files(request: Request):
    db = request.app.state.db
    try:
        # Return files from MongoDB collection
        files = await db["uploads"].find().to_list(length=None)
        return [{"id": str(f["_id"]), "filename": f["filename"], "path": f["path"], "uploaded_at": f["uploaded_at"]} for f in files]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing files: {str(e)}")


@router.delete("/{file_id}")
async def delete_uploaded_file(file_id: str, request: Request):
    db = request.app.state.db
    if not ObjectId.is_valid(file_id):
        raise HTTPException(status_code=400, detail="Invalid file ID")
    
    file_doc = await db["uploads"].find_one({"_id": ObjectId(file_id)})
    if not file_doc:
        raise HTTPException(status_code=404, detail="File not found in DB")

    file_path = file_doc.get("path")
    if file_path and os.path.exists(file_path):
        os.remove(file_path)

    result = await db["uploads"].delete_one({"_id": ObjectId(file_id)})
    return {"message": f"'{file_doc['filename']}' deleted successfully", "deleted_count": result.deleted_count}
