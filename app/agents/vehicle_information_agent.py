from typing import List
from app.models.extraction_result import ExtractionResult


class VehicleInformationAgent:

    def __init__(
        self,
        rss_service,
        launch_filter,
        deduplicator,
        scraper_service,
        extraction_service,
        memory_service,
    ):
        self.rss_service = rss_service
        self.launch_filter = launch_filter
        self.deduplicator = deduplicator
        self.scraper_service = scraper_service
        self.extraction_service = extraction_service
        self.memory_service = memory_service


    def run(self) -> List[ExtractionResult]:

        print("\n===== VEHICLE INFORMATION AGENT STARTED =====\n")

        # STEP 1 — Collect RSS
        articles = self.rss_service.collect_all()
        print(f"Collected: {len(articles)}")

        # STEP 2 — Filter
        filtered = self.launch_filter.filter_articles(articles)
        print(f"After Filtering: {len(filtered)}")

        # STEP 3 — Deduplicate
        unique_articles = self.deduplicator.deduplicate(filtered)
        print(f"After Deduplication: {len(unique_articles)}")

        if not unique_articles:
            print("No articles to process.")
            return []
        
        new_articles = [
            article for article in unique_articles if not self.memory_service.is_processed(article.link)
        ]

        # STEP 4 — Scrape
        scraped_articles = self.scraper_service.scrape_all(
            new_articles[21: 14]
        )
        print(f"Scraped Articles: {len(scraped_articles)}")

        if not scraped_articles:
            print("No content extracted.")
            return []

        # STEP 5 — Extract Vehicle Data
        vehicles = self.extraction_service.extract_all(
            scraped_articles[:3]
        )

        print(f"Vehicles Extracted: {len(vehicles)}")

        print("\n===== AGENT FINISHED =====\n")

        return vehicles