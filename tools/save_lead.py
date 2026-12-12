
from database.operations import save_lead as store_lead
from models.analysis import BusinessAnalysis
from models.business import BusinessCandidate
from models.website import WebsiteInformation


def save_approved_lead(
    candidate: BusinessCandidate,
    website_info: WebsiteInformation,
    analysis: BusinessAnalysis,
    user_approved: bool = False,
) -> int:
    """
    Save a researched business only after explicit user approval.
    """

    if not user_approved:
        raise PermissionError(
            "User approval is required before saving a lead."
        )

    if website_info is None:
        raise ValueError(
            "Website information is required before saving a lead."
        )

    if not analysis.is_business:
        raise ValueError(
            "Cannot save a result that is not classified as a business."
        )

    if not analysis.company_name:
        raise ValueError(
            "Cannot save a lead without a verified company name."
        )

    lead_data = {
        "company_name": analysis.company_name,
        "website": str(website_info.final_url),
        "location": candidate.location,
        "description": candidate.description,
        "source_url": str(candidate.source_url),
        "industry": analysis.industry,
        "services": analysis.services,
        "niche_relevance": analysis.niche_relevance,
        "relevance_reason": analysis.relevance_reason,
        "evidence": analysis.evidence,
        "lead_potential": analysis.lead_potential,
    }

    return store_lead(lead_data)

