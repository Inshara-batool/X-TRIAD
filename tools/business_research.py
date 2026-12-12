import httpx
from pydantic import ValidationError

from models.business import SearchCriteria
from tools.business_analyzer import analyze_business
from tools.business_search import (
    search_businesses,
    structure_business_candidates,
)
from tools.website_extractor import extract_candidate_website


def research_businesses(
    criteria: SearchCriteria
) -> list[dict]:
    """
    Connects business search, website extraction,
    and Gemini business analysis.
    """

    # Tool 1: Search for businesses.
    search_results = search_businesses(criteria)

    # Structure search results into candidates.
    candidates = structure_business_candidates(
        search_results,
        criteria
    )

    research_results = []

    # Process each candidate.
    for candidate in candidates:

        try:
            # Tool 2: Extract website information.
            website_info = extract_candidate_website(candidate)

            # Tool 3: Analyze the extracted information.
            analysis = analyze_business(website_info)

            research_results.append({
                "candidate": candidate,
                "website_information": website_info,
                "analysis": analysis,
                "status": "completed",
                "error": None,
            })

        except (
            httpx.HTTPError,
            ValueError,
            RuntimeError,
            ValidationError,
        ) as exc:

            research_results.append({
                "candidate": candidate,
                "website_information": None,
                "analysis": None,
                "status": "failed",
                "error": str(exc),
            })

    return research_results
