from pydantic import BaseModel

class RSSResult(BaseModel):
    title: str
    link: str
    source: str
    category: str | None = None