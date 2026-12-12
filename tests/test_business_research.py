from models.analysis import BusinessAnalysis
from models.business import BusinessCandidate, SearchCriteria
from models.website import WebsiteInformation
from tools.business_research import research_businesses


def create_candidate(name: str) -> BusinessCandidate:
    return BusinessCandidate(
        company_name=name,
        website=f"https://{name.lower().replace(' ', '')}.com",
        source_url=f"https://{name.lower().replace(' ', '')}.com",
        search_query="Cloud Computing DevOps",
    )


def create_website_information() -> WebsiteInformation:
    return WebsiteInformation(
        requested_url="https://example.com",
        final_url="https://example.com",
        page_title="Example Cloud",
        meta_description="Cloud infrastructure and DevOps services.",
        headings=["Cloud Infrastructure", "DevOps Services"],
        paragraphs=["We provide cloud infrastructure solutions."],
        page_text="Cloud infrastructure and DevOps services.",
    )


def create_analysis() -> BusinessAnalysis:
    return BusinessAnalysis(
        is_business=True,
        company_name="Example Cloud",
        industry="Cloud Computing",
        services=["Cloud Infrastructure", "DevOps"],
        niche_relevance="high",
        relevance_reason="The company provides relevant cloud services.",
        evidence=["Cloud infrastructure services"],
        lead_potential="high",
    )


def create_criteria() -> SearchCriteria:
    return SearchCriteria(
        industry="Cloud Computing",
        keywords=["DevOps", "Cloud Infrastructure"],
        max_results=2,
    )


def setup_pipeline_mocks(monkeypatch, candidates):
    monkeypatch.setattr(
        "tools.business_research.search_businesses",
        lambda criteria: [{"title": candidate.company_name} for candidate 
in candidates],
    )

    monkeypatch.setattr(
        "tools.business_research.structure_business_candidates",
        lambda results, criteria: candidates,
    )


def test_business_research_pipeline_success(monkeypatch):
    candidates = [
        create_candidate("Example Cloud"),
    ]

    setup_pipeline_mocks(monkeypatch, candidates)

    monkeypatch.setattr(
        "tools.business_research.extract_candidate_website",
        lambda candidate: create_website_information(),
    )

    monkeypatch.setattr(
        "tools.business_research.analyze_business",
        lambda website_info: create_analysis(),
    )

    results = research_businesses(create_criteria())

    assert len(results) == 1
    assert results[0]["status"] == "completed"
    assert results[0]["candidate"].company_name == "Example Cloud"
    assert results[0]["website_information"] is not None
    assert results[0]["analysis"].niche_relevance == "high"
    assert results[0]["error"] is None


def test_business_research_handles_website_extraction_failure(monkeypatch):
    candidates = [
        create_candidate("Example Cloud"),
    ]

    setup_pipeline_mocks(monkeypatch, candidates)

    def fail_extraction(candidate):
        raise ValueError("Website extraction failed.")

    monkeypatch.setattr(
        "tools.business_research.extract_candidate_website",
        fail_extraction,
    )

    results = research_businesses(create_criteria())

    assert len(results) == 1
    assert results[0]["status"] == "failed"
    assert results[0]["website_information"] is None
    assert results[0]["analysis"] is None
    assert results[0]["error"] == "Website extraction failed."


def test_business_research_handles_analysis_failure(monkeypatch):
    candidates = [
        create_candidate("Example Cloud"),
    ]

    setup_pipeline_mocks(monkeypatch, candidates)

    monkeypatch.setattr(
        "tools.business_research.extract_candidate_website",
        lambda candidate: create_website_information(),
    )

    def fail_analysis(website_info):
        raise RuntimeError("Gemini analysis failed.")

    monkeypatch.setattr(
        "tools.business_research.analyze_business",
        fail_analysis,
    )

    results = research_businesses(create_criteria())

    assert len(results) == 1
    assert results[0]["status"] == "failed"
    assert results[0]["website_information"] is None
    assert results[0]["analysis"] is None
    assert results[0]["error"] == "Gemini analysis failed."


def test_business_research_continues_after_candidate_failure(monkeypatch):
    candidates = [
        create_candidate("Failed Cloud"),
        create_candidate("Successful Cloud"),
    ]

    setup_pipeline_mocks(monkeypatch, candidates)

    def extract_website(candidate):
        if candidate.company_name == "Failed Cloud":
            raise ValueError("Website unavailable.")

        return create_website_information()

    monkeypatch.setattr(
        "tools.business_research.extract_candidate_website",
        extract_website,
    )

    monkeypatch.setattr(
        "tools.business_research.analyze_business",
        lambda website_info: create_analysis(),
    )

    results = research_businesses(create_criteria())

    assert len(results) == 2

    assert results[0]["status"] == "failed"
    assert results[0]["candidate"].company_name == "Failed Cloud"

    assert results[1]["status"] == "completed"
    assert results[1]["candidate"].company_name == "Successful Cloud"
    assert results[1]["analysis"] is not None
