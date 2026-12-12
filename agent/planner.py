
import json

from agent.prompts import build_planner_prompt
from models.business import SearchCriteria
from services.gemini_service import GeminiService


def create_research_plan(user_request: str) -> SearchCriteria:
    """
    Converts a user's natural-language request
    into validated business research criteria.
    """

    if not user_request or not user_request.strip():
        raise ValueError("User request cannot be empty.")

    gemini = GeminiService()

    prompt = build_planner_prompt(user_request)

    response = gemini.generate_response(prompt)

    response = response.strip()

    # Remove Markdown code fences if Gemini includes them.
    if response.startswith("```"):
        response = response.split("\n", 1)[1]

    if response.endswith("```"):
        response = response.rsplit("```", 1)[0]

    response = response.strip()

    try:
        plan_data = json.loads(response)

    except json.JSONDecodeError as exc:
        raise ValueError(
            "Gemini returned an invalid research plan."
        ) from exc

    # Validate Gemini's output using our existing model.
    return SearchCriteria.model_validate(plan_data)

