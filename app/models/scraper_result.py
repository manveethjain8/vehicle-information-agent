from pydantic import BaseModel

class ScraperResult(BaseModel):
    title: str
    link: str
    source: str
    category: str 
    content: str 
    scrapped_at: str