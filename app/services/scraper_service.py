import trafilatura
from datetime import datetime, timezone
from typing import List
from app.models.rss_result import RSSResult
from app.models.scraper_result import ScraperResult
from app.utils.downloader import SmartDownloader

class ScraperService:
    def scrape_article(self, article: RSSResult) -> ScraperResult | None:
        """
        Fetch and extract clean article content

        """

        downloader = SmartDownloader()


        try:
            downloaded = downloader.download(article.link)

            if not downloaded:
                print(f"Failed to download: {article.link}\n")
                return None
            
            text = trafilatura.extract(downloaded)
            
            if not text or len(text) < 200:
                print(f"Content too short: {article.link}")
                return None
            
            scrapped_article = ScraperResult(
                title=article.title,
                link=article.link,
                source=article.source,
                category=article.category, # type: ignore
                content=text.strip(),
                scrapped_at=datetime.now(timezone.utc).isoformat()
            )

            return scrapped_article

        except Exception as e:
            print(f"Error scrapping {article.link}: {e}")
            return None
        
    def scrape_all(self, articles: List[RSSResult]) -> List[ScraperResult]:
        """
        Scrape multiple articles
        
        """

        scrapped_articles = []

        for article in articles:
            enriched = self.scrape_article(article=article)

            if enriched:
                scrapped_articles.append(enriched)

        return scrapped_articles

            