import re
from app.models.rss_result import RSSResult

class LaunchFilter:
    def __init__(self) -> None:
        self.categories = {
            "launch": [
                "launch", "launches", "launched",
                "unveil", "unveiled", "unveils",
                "debut", "debuts", "makes debut",
                "reveal", "revealed", "reveals",
                "introduce", "introduces", "introduced",
                "announce", "announces", "announced",
                "arrives", "arrival",
                "goes on sale", "on sale",
                "pricing", "price revealed",
                "all-new", "new generation", "next-gen"
            ],
            "facelift": [
                "facelift", "refresh", "refreshed",
                "updated", "update",
                "mid-cycle",
                "revised", "redesigned",
                "gets new", "gets updated"
            ],
            "rumor": [
                "rumor", "rumored",
                "spy", "spotted", "spied",
                "render", "rendered",
                "leak", "leaked",
                "teaser", "teased"
            ],
            "review": [
                "review",
                "first drive", "first ride",
                "road test",
                "comparison",
                "vs",
                "tested"
            ],
            "motorsport": [
                "f1", "formula 1", "motogp",
                "grand prix", "gp",
                "race", "racing",
                "qualifying", "practice",
                "championship",
                "driver", "team",
                "podium", "season",
                "calendar"
            ],

            "event": [
                "auto show",
                "expo",
                "festival",
                "award"
            ]
        }



    def classify_article(self, title: str) -> str:

        title_lower = title.lower()

        priority_order = [
            "review",
            "motorsport",
            "event",
            "launch",
            "facelift",
            "rumor"
        ]

        for category in priority_order:
            for word in self.categories.get(category, []):
                pattern = rf"\b{re.escape(word)}\b"

                if re.search(pattern, title_lower):
                    return category

        return "other"


    def filter_articles(self, articles: list[RSSResult]) -> list[RSSResult]:

        filtered = []

        for article in articles:
            category = self.classify_article(article.title)
            article.category = category

            EXCLUDED = {"review", "motorsport", "event", "other"}

            if category not in EXCLUDED:
                filtered.append(article)

        return filtered

