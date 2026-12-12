
import pytest
from pydantic import ValidationError

from models.analysis import BusinessAnalysis
from models.website import WebsiteInformation
from tools.business_analyzer import analyze_business


def create_website_info():
    return WebsiteInformation(
        requested_url="https://example.com",
        final_url="https://example.com",
        page_title="Example Cloud",
        meta_description="Cloud infrastructure services.",
        headings=["Cloud Infrastructure"],
        paragraphs=["We provide cloud infrastructure and DevOps."],
        page_text="Example Cloud provides cloud infrastructure and DevOps services.",

    )


def valid_analysis_data():
    return {
        "is_business": True,
        "company_name": "Example Cloud",
        "industry": "Cloud Computing",
        "services": ["Cloud Infrastructure", "DevOps"],
        "niche_relevance": "high",
        "relevance_reason": "Directly provides cloud services.",
        "evidence": ["Provides cloud infrastructure."],
        "lead_potential": "high",
    }


def test_business_analysis_accepts_valid_data():

    analysis = BusinessAnalysis(**valid_analysis_data())

    assert analysis.is_business is True
    assert analysis.company_name == "Example Cloud"
    assert analysis.niche_relevance == "high"
    assert analysis.lead_potential == "high"


def test_business_analysis_rejects_invalid_relevance():

    data = valid_analysis_data()
    data["niche_relevance"] = "excellent"

    with pytest.raises(ValidationError):
        BusinessAnalysis(**data)


def test_business_analysis_rejects_invalid_lead_potential():

    data = valid_analysis_data()
    data["lead_potential"] = "excellent"

    with pytest.raises(ValidationError):
        BusinessAnalysis(**data)


def test_business_analysis_uses_empty_list_defaults():

    data = valid_analysis_data()
    data.pop("services")
    data.pop("evidence")

    analysis = BusinessAnalysis(**data)

    assert analysis.services == []
    assert analysis.evidence == []


def test_analyze_business_with_mocked_gemini(monkeypatch):

    expected_data = valid_analysis_data()
    calls = []

    class FakeGeminiService:

        def generate_response(self, prompt):

            calls.append(prompt)

            import json
            return json.dumps(expected_data)

    monkeypatch.setattr(
        "tools.business_analyzer.GeminiService",
        FakeGeminiService,
    )

    result = analyze_business(create_website_info())

    assert isinstance(result, BusinessAnalysis)
    assert result.company_name == "Example Cloud"
    assert result.services == ["Cloud Infrastructure", "DevOps"]
    assert len(calls) == 1
    assert "Example Cloud" in calls[0]


def test_analyze_business_handles_markdown_code_fences(monkeypatch):

    import json

    response = "```json\n" + json.dumps(
        valid_analysis_data()
    ) + "\n```"

    class FakeGeminiService:

        def generate_response(self, prompt):
            return response

    monkeypatch.setattr(
        "tools.business_analyzer.GeminiService",
        FakeGeminiService,
    )

    result = analyze_business(create_website_info())

    assert result.company_name == "Example Cloud"


def test_analyze_business_rejects_invalid_json(monkeypatch):

    class FakeGeminiService:

        def generate_response(self, prompt):
            return "This is not valid JSON."

    monkeypatch.setattr(
        "tools.business_analyzer.GeminiService",
        FakeGeminiService,
    )

    with pytest.raises(ValidationError):
        analyze_business(create_website_info())

