from pymongo import MongoClient
from datetime import datetime, timezone
from app.config import settings

from app.models.extraction_result import ExtractionResult

class StorageService:
    def __init__(self) -> None:
        self.mongo_uri = settings.MONGO_DB_URI
        self.db_name = "vehicle_news"

        client = MongoClient(self.mongo_uri)

        self.db = client[self.db_name]
        self.collection = self.db["vehicles"]

        self.collection.create_index(
            "article_url",
            unique=True
        )

    def save_vehicle(self, vehicle: ExtractionResult) -> bool:
        try:
            data = vehicle.model_dump()
            data["created_at"] = datetime.now(timezone.utc).isoformat()

            self.collection.insert_one(data)

            print(f"[✓] Stored: {vehicle.vehicle_name}")
            return True

        except Exception:
            print("[!] Duplicate article skipped")
            return False
        
    def save_all(self, vehicles):

        for vehicle in vehicles:
            self.save_vehicle(vehicle)