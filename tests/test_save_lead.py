import pytest

from models.analysis import BusinessAnalysis
from models.business import BusinessCandidate
from models.website import WebsiteInformation
from tools.save_lead import save_approved_lead


def create_test_data():

    candidate = BusinessCandidate(
        company_name="Test Cloud",
        website=None,
        location="United States",
        description="Cloud infrastructure provider",
        source_url="https://example.com/test-cloud",
        search_query="Cloud infrastructure providers",
    )

    website_info = WebsiteInformation(
        requested_url="https://example.com/test-cloud",
        final_url="https://example.com/test-cloud",
        page_title="Test Cloud",
        page_text="Test Cloud provides cloud infrastructure services.",
    )

    analysis = BusinessAnalysis(
        is_business=True,
        company_name="Test Cloud",
        industry="Cloud Computing",
        services=["Cloud Infrastructure", "DevOps"],
        niche_relevance="high",
        relevance_reason="Directly provides cloud infrastructure services.",
        evidence=["Provides cloud infrastructure services."],
        lead_potential="high",
    )

    return candidate, website_info, analysis


def test_reject_without_approval():

    candidate, website_info, analysis = create_test_data()

    with pytest.raises(PermissionError):
        save_approved_lead(
            candidate,
            website_info,
            analysis,
        )


def test_reject_non_business():

    candidate, website_info, analysis = create_test_data()

    analysis.is_business = False

    with pytest.raises(ValueError):
        save_approved_lead(
            candidate,
            website_info,
            analysis,
            user_approved=True,
        )


def test_save_approved_lead(monkeypatch):

    candidate, website_info, analysis = create_test_data()

    saved_data = {}

    def fake_store_lead(lead_data):
        saved_data.update(lead_data)
        return 123

    monkeypatch.setattr(
        "tools.save_lead.store_lead",
        fake_store_lead,
    )

    lead_id = save_approved_lead(
        candidate,
        website_info,
        analysis,
        user_approved=True,
    )

    assert lead_id == 123
    assert saved_data["company_name"] == "Test Cloud"
    assert saved_data["industry"] == "Cloud Computing"
    assert saved_data["services"] == ["Cloud Infrastructure", "DevOps"]
