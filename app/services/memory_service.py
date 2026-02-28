import json
from pathlib import Path

class MemoryService:
    """
    Agent memory storing processed article links.
    """

    def __init__(self, memory_file="processed_articles.json") -> None:
        self.memory_path = Path(memory_file)

        if not self.memory_path.exists():
            self._save(set())

        self.processed_urls = self._load()

    def _normalize(self, url: str) -> str:
        """
        Normalize URL to avoid duplicates caused
        by tracking parameters.
        """
        if not url:
            return ""

        return url.split("?")[0].strip().lower()
    
    def _load(self) -> set[str]:
        try:
            with open(self.memory_path, "r") as f:
                data = json.load(f)
                return set(data)
        except Exception:
            return set()
        
    def _save(self, data: set[str]):
        with open(self.memory_path, "w") as f:
            json.dump(list(data), f, indent=2)   

    def is_processed(self, url: str) -> bool:
        normalized = self._normalize(url)
        return normalized in self.processed_urls
    
    def mark_processed(self, url: str):

        normalized = self._normalize(url)

        if normalized not in self.processed_urls:
            self.processed_urls.add(normalized)
            self._save(self.processed_urls)