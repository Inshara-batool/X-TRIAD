from tools.business_research import research_businesses
from tools.save_lead import save_approved_lead

TOOL_REGISTRY = {
    "research_businesses": research_businesses,
    "save_approved_lead": save_approved_lead,
}


def get_tool(tool_name: str):
    """
    Retrieves a registered tool by its name.
    """

    if tool_name not in TOOL_REGISTRY:
        raise ValueError(
            f"Unknown tool: {tool_name}"
        )

    return TOOL_REGISTRY[tool_name]


def list_available_tools() -> list[str]:
    """
    Returns the names of all registered tools.
    """

    return list(TOOL_REGISTRY.keys())
