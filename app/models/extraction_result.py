from pydantic import BaseModel
from typing import List

class ExtractionResult(BaseModel):
    event_type: str
    vehicle_name: str
    brand: str
    launch_date: str
    price: str
    battery_capacity: str
    range: str
    engine: str
    fuel_type: str
    segment: str
    summary: str
    target: str
    source: str
    article_url: str
    title: str