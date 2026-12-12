from models.analysis import BusinessAnalysis
from models.website import WebsiteInformation
from services.gemini_service import GeminiService


def analyze_business(
    website_info: WebsiteInformation
) -> BusinessAnalysis:
    """
    Analyzes extracted website information using Gemini.
    """

    gemini = GeminiService()

    prompt = f"""
You are the business intelligence analyst of X-TRIAD.

Your task is to evaluate whether a webpage represents
a real business and whether that business is relevant
to our target industry.

TARGET INDUSTRIES:
- Cloud Computing
- DevOps
- DevSecOps
- Infrastructure Engineering
- Cloud Infrastructure
- IT Infrastructure Services

WEBSITE INFORMATION:

Page Title:
{website_info.page_title}

Meta Description:
{website_info.meta_description}

Headings:
{website_info.headings}

Paragraphs:
{website_info.paragraphs}

Page Content:
{website_info.page_text}

ANALYSIS REQUIREMENTS:

1. Determine whether the webpage represents an actual business.
2. Identify the company name if supported by evidence.
3. Identify its industry.
4. Extract the services it actually offers.
5. Classify niche relevance as high, medium, or low.
6. Explain the relevance classification.
7. Provide evidence directly supported by the webpage.
8. Estimate lead potential as high, medium, or low.

IMPORTANT RULES:

- Do not invent company names or services.
- Do not treat an informational article as a business.
- Do not assume that a company offers a service without evidence.
- If information is unavailable, use null or an empty list.
- Base every conclusion on the supplied website information.
- Return only valid JSON matching this structure:

{{
    "is_business": true,
    "company_name": null,
    "industry": null,
    "services": [],
    "niche_relevance": "high",
    "relevance_reason": "Explanation",
    "evidence": [],
    "lead_potential": "medium"
}}
"""

    response = gemini.generate_response(prompt)

    # Remove Markdown code fences if Gemini includes them.
    response = response.strip()

    if response.startswith("```"):
        response = response.split("\n", 1)[1]

    if response.endswith("```"):
        response = response.rsplit("```", 1)[0]

    response = response.strip()

    return BusinessAnalysis.model_validate_json(response)
