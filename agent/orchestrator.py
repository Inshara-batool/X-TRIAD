
from agent.planner import create_research_plan
from agent.tool_registry import get_tool


def run_agent(user_request: str) -> dict:
    """
    Coordinates planning and business research.
    """

    if not user_request or not user_request.strip():
        raise ValueError("User request cannot be empty.")

    # Step 1: Ask Gemini to create a research plan.
    research_plan = create_research_plan(user_request)

    # Step 2: Retrieve the registered research tool.
    research_tool = get_tool("research_businesses")

    # Step 3: Execute business research.
    research_results = research_tool(research_plan)

    # Step 4: Prepare the agent's response.
    completed = [
        result for result in research_results
        if result["status"] == "completed"
    ]

    failed = [
        result for result in research_results
        if result["status"] == "failed"
    ]

    return {
        "status": "completed" if not failed else (
            "partial" if completed else "failed"
        ),
        "research_plan": research_plan,
        "results": research_results,
        "total_candidates": len(research_results),
        "successful_research": len(completed),
        "failed_research": len(failed),
    }


def approve_and_save_lead(
    research_result: dict,
    user_approved: bool = False,
) -> int:
    """
    Saves a researched business only after explicit
    user approval.
    """

    if not user_approved:
        raise PermissionError(
            "Explicit user approval is required."
        )

    if research_result.get("status") != "completed":
        raise ValueError(
            "Only successfully researched results can be saved."
        )

    candidate = research_result["candidate"]
    website_info = research_result["website_information"]
    analysis = research_result["analysis"]

    # Retrieve the registered lead-saving tool.
    save_tool = get_tool("save_approved_lead")

    return save_tool(
        candidate=candidate,
        website_info=website_info,
        analysis=analysis,
        user_approved=True,
    )

