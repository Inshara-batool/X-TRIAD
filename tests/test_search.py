

from models.business import BusinessCandidate, SearchCriteria
from tools.business_search import (
    deduplicate_search_results,
    generate_search_queries,
    search_businesses,
    structure_business_candidates,
)


def create_criteria():
    return SearchCriteria(
        industry="Cloud Computing",
        business_type="Service Provider",
        location="UAE",
        keywords=["DevOps", "Cloud Security"],
        max_results=3,
    )


def test_generate_search_queries():

    criteria = create_criteria()

    queries = generate_search_queries(criteria)

    assert len(queries) == 3

    assert queries[0] == (
        "Service Provider Cloud Computing UAE"
    )

    assert (
        "Service Provider Cloud Computing UAE "
        "specializing in DevOps"
    ) in queries

    assert (
        "Service Provider Cloud Computing UAE "
        "specializing in Cloud Security"
    ) in queries


def test_generate_search_queries_removes_duplicates():

    criteria = SearchCriteria(
        industry="Cloud Computing",
        keywords=["DevOps", "DevOps", " "],
    )

    queries = generate_search_queries(criteria)

    assert len(queries) == 2


def test_deduplicate_search_results():

    results = [
        {
            "title": "Company A",
            "url": "https://www.example.com/cloud/",
        },
        {
            "title": "Company A Duplicate",
            "url": "https://example.com/cloud",
        },
        {
            "title": "Company B",
            "url": "https://example.org",
        },
    ]

    unique = deduplicate_search_results(results)

    assert len(unique) == 2
    assert unique[0]["title"] == "Company A"
    assert unique[1]["title"] == "Company B"


def test_deduplicate_preserves_results_without_urls():

    results = [
        {"title": "Company A"},
        {"title": "Company B"},
    ]

    unique = deduplicate_search_results(results)

    assert len(unique) == 2


def test_structure_business_candidates():

    criteria = create_criteria()

    results = [
        {
            "title": "Cloud Company",
            "url": "https://example.com",
            "content": "Cloud infrastructure services.",
            "search_query": "Cloud Computing UAE",
        },
        {
            "title": "",
            "url": "https://invalid.example",
        },
        {
            "url": "https://missing-title.example",
        },
        {
            "title": "Invalid URL",
            "url": "not-a-valid-url",
        },
    ]

    candidates = structure_business_candidates(
        results,
        criteria,
    )

    assert len(candidates) == 1

    candidate = candidates[0]

    assert isinstance(candidate, BusinessCandidate)
    assert candidate.company_name == "Cloud Company"
    assert candidate.location == "UAE"
    assert candidate.description == "Cloud infrastructure services."
    assert candidate.search_query == "Cloud Computing UAE"


def test_search_businesses_uses_mocked_tavily(monkeypatch):

    calls = []

    class FakeTavilyService:

        def search(self, query, max_results):

            calls.append((query, max_results))

            return [
                {
                    "title": "Cloud Company",
                    "url": "https://example.com",
                    "content": "Cloud infrastructure services.",
                }
            ]

    monkeypatch.setattr(
        "tools.business_search.TavilyService",
        FakeTavilyService,
    )

    results = search_businesses(create_criteria())

    assert len(calls) == 3
    assert all(limit == 3 for _, limit in calls)
    assert len(results) == 1
    assert results[0]["title"] == "Cloud Company"
    assert results[0]["search_query"] == calls[0][0]

def test_search_businesses_enforces_global_max_results(monkeypatch):

    class FakeTavilyService:

        def search(self, query, max_results):

            return [
                {
                    "title": f"Company {query}",
                    "url": f"https://{query.replace(' ', 
'-')}.example.com",
                    "content": "Cloud infrastructure services.",
                }
            ]

    monkeypatch.setattr(
        "tools.business_search.TavilyService",
        FakeTavilyService,
    )

    criteria = create_criteria()
    criteria.max_results = 1

    results = search_businesses(criteria)

    assert len(results) == 1
