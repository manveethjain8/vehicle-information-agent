from typing import Optional, Dict
from pydantic import ValidationError

from app.models.extraction_result import ExtractionResult


class ExtractionValidator:

    def validate(
        self,
        data: Dict,
        article
    ) -> Optional[ExtractionResult]:

        try:
            return ExtractionResult(
                event_type=data.get("event_type", ""),
                vehicle_name=data.get("vehicle_name", ""),
                brand=data.get("brand", ""),
                launch_date=data.get("launch_date", ""),
                price=data.get("price", ""),
                battery_capacity=data.get("battery_capacity", ""),
                range=data.get("range", ""),
                engine=data.get("engine", ""),
                fuel_type=data.get("fuel_type", ""),
                segment=data.get("segment", ""),
                summary=data.get("summary", ""),
                target=data.get("target", ""),
                source=article.source,
                article_url=article.link,
                title=article.title
            )

        except ValidationError as e:
            print("\n[X] Validation failed")
            print(e)

            return None