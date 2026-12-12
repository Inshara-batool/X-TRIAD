
from pydantic import BaseModel, Field, HttpUrl


class WebsiteInformation(BaseModel):
    """Stores structured information extracted from a webpage."""

    requested_url: HttpUrl

    final_url: HttpUrl

    page_title: str | None = None

    meta_description: str | None = None

    headings: list[str] = Field(default_factory=list)

    paragraphs: list[str] = Field(default_factory=list)

    page_text: str = ""

