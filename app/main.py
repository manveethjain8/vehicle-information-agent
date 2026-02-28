from app.utils.gemini_client import get_gemini_model
from app.services.rss_service import RSSService
from app.utils.launch_filter import LaunchFilter
from app.utils.deduplicator import Deduplicator
from app.services.scraper_service import ScraperService
from app.services.extraction_service import ExtractionService
from app.agents.vehicle_information_agent import VehicleInformationAgent
from app.utils.validator import ExtractionValidator
from app.services.storage_service import StorageService
from app.services.memory_service import MemoryService


def agent_call():
    model = get_gemini_model()
    validator = ExtractionValidator()
    storage_service = StorageService()
    memory_service=MemoryService()

    

    agent = VehicleInformationAgent(
        rss_service=RSSService(),
        launch_filter=LaunchFilter(),
        deduplicator=Deduplicator(),
        scraper_service=ScraperService(),
        extraction_service=ExtractionService(model=model, validator=validator, memory_service=memory_service, storage_service=storage_service),
        memory_service=memory_service
    )

    vehicles = agent.run()

    for v in vehicles[:5]:
        print(v)

if __name__ == "__main__":
    agent_call()