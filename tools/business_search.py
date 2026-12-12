from urllib.parse import urlsplit, urlunsplit

from pydantic import ValidationError

from models.business import BusinessCandidate, SearchCriteria
from services.tavily_service import TavilyService


def generate_search_queries(criteria: SearchCriteria) -> list[str]:
    """Generate targeted web search queries from business criteria."""

    queries = []

    base_parts = [
        criteria.business_type,
        criteria.industry,
        criteria.location
    ]

    base_query = " ".join(
        part.strip() for part in base_parts if part and part.strip()
    )

    if base_query:
        queries.append(base_query)

    for keyword in criteria.keywords:
        keyword = keyword.strip()

        if keyword:
            keyword_parts = [
                criteria.business_type,
                criteria.industry,
                criteria.location
            ]

            keyword_base = " ".join(
                part.strip()
                for part in keyword_parts
                if part and part.strip()
            )

            keyword_query = (
                f"{keyword_base} specializing in {keyword}"
                if keyword_base
                else keyword
            )

            if keyword_query:
                queries.append(keyword_query)

    # Remove duplicate queries while preserving their order.
    unique_queries = list(dict.fromkeys(queries))

    return unique_queries

def search_businesses(criteria: SearchCriteria) -> list[dict]:
    """Execute generated search queries through Tavily."""

    queries = generate_search_queries(criteria)

    tavily = TavilyService()

    all_results = []

    for query in queries:
        results = tavily.search(
            query=query,
            max_results=criteria.max_results
        )

        for result in results:
            result["search_query"] = query
            all_results.append(result)

    unique_results = deduplicate_search_results(all_results)

    return unique_results[:criteria.max_results]

def deduplicate_search_results(results: list[dict]) -> list[dict]:
    """Remove duplicate search results using normalized URLs."""

    unique_results = []
    seen_urls = set()

    for result in results:
        url = result.get("url")

        if not url:
            unique_results.append(result)
            continue

        parts = urlsplit(url.strip())

        hostname = (parts.hostname or "").lower()

        hostname = hostname.removeprefix("www.")

        normalized_url = urlunsplit((
            parts.scheme.lower(),
            hostname,
            parts.path.rstrip("/"),
            parts.query,
            ""
        ))

        if normalized_url not in seen_urls:
            seen_urls.add(normalized_url)
            unique_results.append(result)

    return unique_results

def structure_business_candidates(
    results: list[dict],
    criteria: SearchCriteria
) -> list[BusinessCandidate]:
    """Convert raw search results into validated business candidates."""

    candidates = []

    for result in results:
        title = result.get("title")
        url = result.get("url")

        if not title or not url:
            continue

        try:
            candidate = BusinessCandidate(
                company_name=title.strip(),
                website=None,
                location=criteria.location,
                description=result.get("content"),
                source_url=url,
                search_query=result.get("search_query", "")
            )

            candidates.append(candidate)

        except ValidationError as exc:
            print(f"Skipping invalid search result: {exc}")

    return candidates
