import feedparser 
from typing import List, Dict
from app.models.rss_result import RSSResult

class RSSService:
    def __init__(self) -> None:
        self.feeds = {

            "Motor1_Global": "https://www.motor1.com/rss/news/all/",
            "Carscoops_Global": "https://www.carscoops.com/feed/",

            "AutoExpress_Europe": "https://www.autoexpress.co.uk/feed/all",
            "Autocar_UK": "https://www.autocar.co.uk/rss",

            "Electrek_EV": "https://electrek.co/feed/",

            "CarNewsChina": "https://carnewschina.com/feed/",

            "RideApart_Global": "https://www.rideapart.com/rss/news/all/",
            "MoreBikes_Global": "https://www.morebikes.co.uk/feed/",
            "MCNews_Global": "https://mcnews.com.au/feed/",

            "Autocar_India": "https://www.autocarindia.com/rss/all",
            "Rushlane_India": "https://www.rushlane.com/feed",
            "Motorbeam_India": "https://www.motorbeam.com/feed/",
        }

    def fetch_feed(self, source_name: str, url: str) -> List[RSSResult]:
        """
        Fetch and normalize one RSS feed
        
        """

        feed = feedparser.parse(url)
        
        articles = []

        for entry in feed.entries:
            article = {
                "title": entry.get("title", ""),
                "link": entry.get("link", ""),
                "source": source_name
            }


            if article["title"] and article["link"]:
                articles.append(article)


        articles = [RSSResult(**item) for item in articles]
        return articles
    

    def collect_all(self) -> List[RSSResult]:
        """
        Fetch all feed and merge
        
        """

        all_articles = []

        for source_name, url in self.feeds.items():
            try:
                articles = self.fetch_feed(source_name=source_name, url=url)
                all_articles.extend(articles)
                print(f"Fetched {len(articles)} from {source_name}")
            except Exception as e:
                print(f"Error fetching {source_name}: {e}")

        return all_articles
    