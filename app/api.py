from fastapi import FastAPI
from pymongo import MongoClient
from app.config import settings

app = FastAPI()

client = MongoClient(settings.MONGO_DB_URI)
db = client["vehicle_news"]

@app.get("/")
def home():
    return {"status": "Vehicle AI Backend Running"}

@app.get("/vehicles")
def get_vehicles():
    vehicles = list(
        db.vehicles
        .find()
        .sort("created_at", -1)   # descending order
    )

    # Convert ObjectId → string
    for v in vehicles:
        v["_id"] = str(v["_id"])

    return vehicles