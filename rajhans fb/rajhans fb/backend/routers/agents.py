from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from bson import ObjectId

router = APIRouter(
    prefix="/agents",
    tags=["Agents"]
)

# ---------- Models ----------
class Agent(BaseModel):
    name: str
    phone: str
    email: Optional[EmailStr] = None
    branch: Optional[str] = None

class AgentUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    branch: Optional[str] = None

# ---------- Helpers ----------
def serialize_agent(agent: dict) -> dict:
    return {
        "id": str(agent["_id"]),
        "name": agent.get("name"),
        "phone": agent.get("phone"),
        "email": agent.get("email"),
        "branch": agent.get("branch")
    }

# ---------- Routes ----------
@router.get("/", response_model=List[dict])
async def get_agents(request: Request):
    collection = request.app.state.db["agents"]
    agents = await collection.find().to_list(length=None)
    return [serialize_agent(a) for a in agents]

@router.post("/", response_model=dict)
async def add_agent(agent: Agent, request: Request):
    collection = request.app.state.db["agents"]
    result = await collection.insert_one(agent.dict())
    return {"id": str(result.inserted_id), "message": "Agent created successfully"}

@router.get("/{agent_id}", response_model=dict)
async def get_agent(agent_id: str, request: Request):
    collection = request.app.state.db["agents"]
    if not ObjectId.is_valid(agent_id):
        raise HTTPException(status_code=400, detail="Invalid agent ID")
    agent = await collection.find_one({"_id": ObjectId(agent_id)})
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return serialize_agent(agent)

@router.put("/{agent_id}", response_model=dict)
async def update_agent(agent_id: str, update_data: AgentUpdate, request: Request):
    collection = request.app.state.db["agents"]
    if not ObjectId.is_valid(agent_id):
        raise HTTPException(status_code=400, detail="Invalid agent ID")
    update_dict = {k: v for k, v in update_data.dict().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=400, detail="No fields to update")
    result = await collection.update_one({"_id": ObjectId(agent_id)}, {"$set": update_dict})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"message": "Agent updated successfully"}

@router.delete("/{agent_id}", response_model=dict)
async def delete_agent(agent_id: str, request: Request):
    collection = request.app.state.db["agents"]
    if not ObjectId.is_valid(agent_id):
        raise HTTPException(status_code=400, detail="Invalid agent ID")
    result = await collection.delete_one({"_id": ObjectId(agent_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"message": "Agent deleted successfully"}
