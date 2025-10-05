# seed_db.py
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")

client = AsyncIOMotorClient(MONGO_URI)
db = client["rajhans_db"]

sample_agents = [
    {
        "_id": ObjectId(),  # let’s assign IDs so you see them
        "name": "Alice Agent",
        "phone": "9991112222",
        "email": "alice@agency.com",
        "branch": "Bangalore"
    },
    {
        "_id": ObjectId(),
        "name": "Bob Broker",
        "phone": "8885553333",
        "email": "bob@agency.com",
        "branch": "Mumbai"
    }
]

sample_dealers = [
    {
        "_id": ObjectId(),
        "name": "Sharma Motors",
        "phone": "7774443333",
        "email": "info@sharmamotors.com",
        "location": "Delhi"
    },
    {
        "_id": ObjectId(),
        "name": "Patel Auto",
        "phone": "6662221111",
        "email": "sales@patelauto.com",
        "location": "Ahmedabad"
    }
]

async def seed():
    # clear old data
    await db["agents"].delete_many({})
    await db["dealers"].delete_many({})
    # insert new
    await db["agents"].insert_many(sample_agents)
    await db["dealers"].insert_many(sample_dealers)
    print("✅ Seed data inserted!")
    print("Agent IDs:")
    for a in sample_agents:
        print("  ", a["_id"])
    print("Dealer IDs:")
    for d in sample_dealers:
        print("  ", d["_id"])

if __name__ == "__main__":
    asyncio.run(seed())
