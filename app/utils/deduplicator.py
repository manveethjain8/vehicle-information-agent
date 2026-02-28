import hashlib
from typing import List
from app.models.rss_result import RSSResult

class Deduplicator:
    def __init__(self) -> None:
        self.seen_urls = set()
        self.seen_title_hashes = set()

    def _normalize_url(self, url: str) -> str:
        """
        Basic URL normalization
        Remove tracking params after '?'
        
        """

        if not url:
            return ""
        
        return url.split("?")[0].strip().lower()
    
    def _hash_title(self, title: str) -> str:
        """
        Create hash of normalized title
        
        """

        normalized = title.strip().lower()
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def deduplicate(self, articles: List[RSSResult]) -> List[RSSResult]:
        unique_articles = []

        for article in articles:
            normalized_url = self._normalize_url(article.link)
            title_hash = self._hash_title(article.title)

            if normalized_url in self.seen_urls:
                continue

            if title_hash in self.seen_title_hashes:
                continue

            self.seen_urls.add(normalized_url)
            self.seen_title_hashes.add(title_hash)

            unique_articles.append(article)

        return unique_articles