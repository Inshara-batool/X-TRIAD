from pydantic import BaseModel, Field, HttpUrl, model_validator


class SearchCriteria(BaseModel):
    """Defines and validates user business search criteria."""

    industry: str | None = None

    business_type: str | None = None

    location: str | None = None

    keywords: list[str] = Field(default_factory=list)

    max_results: int = Field(default=5, ge=1, le=20)

    @model_validator(mode="after")
    def validate_search_criteria(self):

        if not any([
            self.industry,
            self.business_type,
            self.location,
            self.keywords
        ]):
            raise ValueError(
                "At least one search criterion must be provided."
            )

        return self


class BusinessCandidate(BaseModel):
    """Represents a business discovered through web research."""

    company_name: str = Field(min_length=1)
    website: HttpUrl | None = None
    location: str | None = None
    description: str | None = None
    source_url: HttpUrl
    search_query: str


class WebsiteExtractionInput(BaseModel):
    """Validates the URL selected for website extraction."""

    url: HttpUrl


