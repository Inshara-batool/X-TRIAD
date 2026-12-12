from typing import Literal

from pydantic import BaseModel, Field


class BusinessAnalysis(BaseModel):
    """Stores Gemini's structured business analysis."""

    is_business: bool

    company_name: str | None = None

    industry: str | None = None

    services: list[str] = Field(default_factory=list)

    niche_relevance: Literal[
        "high",
        "medium",
        "low"
    ]

    relevance_reason: str

    evidence: list[str] = Field(default_factory=list)

    lead_potential: Literal[
        "high",
        "medium",
        "low"
    ]
