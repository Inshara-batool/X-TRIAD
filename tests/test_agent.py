
import pytest

from agent.orchestrator import (
    approve_and_save_lead,
    run_agent,
)
from models.business import SearchCriteria


def test_run_agent():
    plan = SearchCriteria(
        industry="DevSecOps",
        location="United Kingdom",
        keywords=["Cloud Security"],
        max_results=5,
    )

    fake_results = [
        {
            "candidate": "test candidate",
            "website_information": "test website",
            "analysis": "test analysis",
            "status": "completed",
            "error": None,
        }
    ]

    from agent import orchestrator

    orchestrator.create_research_plan = lambda request: plan
    orchestrator.get_tool = lambda name: (
        lambda criteria: fake_results
    )

    response = run_agent("Find DevSecOps companies in the UK")

    assert response["status"] == "completed"
    assert response["total_candidates"] == 1
    assert response["successful_research"] == 1
    assert response["failed_research"] == 0
    assert response["research_plan"] == plan


def test_agent_rejects_empty_request():
    with pytest.raises(ValueError):
        run_agent("")


def test_reject_save_without_approval():
    with pytest.raises(PermissionError):
        approve_and_save_lead(
            research_result={},
            user_approved=False,
        )


def test_reject_saving_failed_research():
    with pytest.raises(ValueError):
        approve_and_save_lead(
            research_result={"status": "failed"},
            user_approved=True,
        )

