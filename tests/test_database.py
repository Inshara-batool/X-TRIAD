import sqlite3
from types import SimpleNamespace

import pytest

from database import operations
from database.connection import SCHEMA_PATH


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    db_path = tmp_path / "test_x_triad.db"

    def get_test_connection():
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(
        operations,
        "get_connection",
        get_test_connection,
    )

    connection = get_test_connection()
    try:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.executescript(schema)
    finally:
        connection.close()

    return db_path


def test_empty_database_returns_empty_lists(isolated_database):
    assert operations.get_all_leads() == []
    assert operations.get_research_history() == []


def test_save_and_retrieve_lead(isolated_database):
    lead_data = {
        "company_name": "Test Cloud",
        "website": "testcloud.example",
        "location": "UAE",
        "description": "Cloud infrastructure provider.",
        "source_url": "testcloud.example/source",
        "industry": "Cloud Computing",
        "services": ["Cloud Infrastructure", "DevOps"],
        "niche_relevance": "high",
        "relevance_reason": "Directly provides cloud services.",
        "evidence": ["Provides cloud infrastructure."],
        "lead_potential": "high",
    }

    lead_id = operations.save_lead(lead_data)
    leads = operations.get_all_leads()

    assert lead_id == 1
    assert len(leads) == 1
    assert leads[0]["company_name"] == "Test Cloud"
    assert leads[0]["services"] == ["Cloud Infrastructure", "DevOps"]
    assert leads[0]["evidence"] == ["Provides cloud infrastructure."]
    assert leads[0]["location"] == "UAE"


def test_save_and_retrieve_research_history(isolated_database):
    candidate = SimpleNamespace(
        company_name="Test Cloud",
        source_url="testcloud.example/source",
    )

    analysis = SimpleNamespace(
        company_name="Test Cloud",
        niche_relevance="high",
        lead_potential="high",
    )

    response = {
        "research_plan": {
            "industry": "Cloud Computing",
            "business_type": "Service Provider",
            "location": "UAE",
            "keywords": ["DevOps", "Infrastructure"],
            "max_results": 3,
        },
        "status": "completed",
        "total_candidates": 1,
        "successful_research": 1,
        "failed_research": 0,
        "results": [
            {
                "candidate": candidate,
                "analysis": analysis,
                "status": "success",
            }
        ],
    }

    history_id = operations.save_research_history(
        "Find cloud providers in UAE",
        response,
    )

    history = operations.get_research_history()

    assert history_id == 1
    assert len(history) == 1
    assert history[0]["user_request"] == "Find cloud providers in UAE"
    assert history[0]["industry"] == "Cloud Computing"
    assert history[0]["keywords"] == ["DevOps", "Infrastructure"]
    assert history[0]["total_candidates"] == 1
    assert history[0]["results_summary"][0]["company_name"] == "Test Cloud"
    assert history[0]["results_summary"][0]["niche_relevance"] == "high"


def test_database_rejects_duplicate_lead_source(isolated_database):
    lead_data = {
        "company_name": "Test Cloud",
        "source_url": "testcloud.example/source",
        "niche_relevance": "high",
        "relevance_reason": "Relevant cloud services.",
        "lead_potential": "high",
    }

    operations.save_lead(lead_data)

    with pytest.raises(sqlite3.IntegrityError):
        operations.save_lead(lead_data)
