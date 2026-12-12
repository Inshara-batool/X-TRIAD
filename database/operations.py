
import json

from database.connection import get_connection


def save_lead(lead_data: dict) -> int:
    """Save an approved lead and return its database ID."""

    query = """
        INSERT INTO leads (
            company_name,
            website,
            location,
            description,
            source_url,
            industry,
            services,
            niche_relevance,
            relevance_reason,
            evidence,
            lead_potential
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = (
        lead_data["company_name"],
        lead_data.get("website"),
        lead_data.get("location"),
        lead_data.get("description"),
        lead_data["source_url"],
        lead_data.get("industry"),
        json.dumps(lead_data.get("services", [])),
        lead_data["niche_relevance"],
        lead_data["relevance_reason"],
        json.dumps(lead_data.get("evidence", [])),
        lead_data["lead_potential"],
    )

    with get_connection() as connection:
        cursor = connection.execute(query, values)
        return cursor.lastrowid


def get_all_leads() -> list[dict]:
    """Retrieve all saved leads, newest first."""

    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM leads ORDER BY created_at DESC"
        ).fetchall()

    leads = []

    for row in rows:
        lead = dict(row)
        lead["services"] = json.loads(lead["services"])
        lead["evidence"] = json.loads(lead["evidence"])
        leads.append(lead)

    return leads


def save_research_history(
    user_request: str,
    response: dict,
) -> int:
    """Persist a research execution and its result summary."""

    plan = response["research_plan"]

    if hasattr(plan, "model_dump"):
        plan_data = plan.model_dump()
    else:
        plan_data = dict(plan)

    results_summary = []

    for result in response.get("results", []):

        candidate = result.get("candidate")
        analysis = result.get("analysis")

        if candidate is None:
            continue

        company_name = (
            getattr(analysis, "company_name", None)
            if analysis else None
        ) or getattr(candidate, "company_name", "Unknown")

        results_summary.append({
            "company_name": company_name,
            "status": result.get("status", "unknown"),
            "niche_relevance": (
                getattr(analysis, "niche_relevance", None)
                if analysis else None
            ),
            "lead_potential": (
                getattr(analysis, "lead_potential", None)
                if analysis else None
            ),
            "source_url": (
                str(candidate.source_url)
                if getattr(candidate, "source_url", None)
                else None
            ),
        })

    query = """
        INSERT INTO research_history (
            user_request,
            industry,
            business_type,
            location,
            keywords,
            max_results,
            status,
            total_candidates,
            successful_research,
            failed_research,
            results_summary
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = (
        user_request,
        plan_data.get("industry"),
        plan_data.get("business_type"),
        plan_data.get("location"),
        json.dumps(plan_data.get("keywords", [])),
        plan_data.get("max_results", 5),
        response["status"],
        response["total_candidates"],
        response["successful_research"],
        response["failed_research"],
        json.dumps(results_summary),
    )

    with get_connection() as connection:
        cursor = connection.execute(query, values)
        return cursor.lastrowid


def get_research_history() -> list[dict]:
    """Retrieve previous research executions, newest first."""

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM research_history
            ORDER BY created_at DESC
            """
        ).fetchall()

    history = []

    for row in rows:
        record = dict(row)
        record["keywords"] = json.loads(record["keywords"])
        record["results_summary"] = json.loads(
            record["results_summary"]
        )
        history.append(record)

    return history

