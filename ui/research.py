
import streamlit as st

from agent.orchestrator import run_agent
from database.operations import save_research_history


def render_research():

    st.title("AI Research")

    st.caption(
        "Discover businesses through autonomous web research "
        "and AI-powered analysis."
    )

    st.divider()

    st.subheader("Start a Research Mission")

    user_request = st.text_area(
        "Describe what you want X-TRIAD to research",
        placeholder=(
            "Example: Find cloud infrastructure service "
            "providers in the UAE."
        ),
        height=130,
        key="research_request",
    )

    if st.button(
        "Start AI Research",
        type="primary",
        disabled=not user_request.strip(),
        use_container_width=True,
    ):

        st.session_state.pop("research_response", None)
        st.session_state.pop("research_history_id", None)
        st.session_state.pop("research_error", None)
        st.session_state.pop("research_history_error", None)

        st.session_state.pop("research_response", None)
        st.session_state.pop("research_history_id", None)
        st.session_state.pop("research_error", None)
        st.session_state.pop("research_history_error", None)

        for key in list(st.session_state.keys()):
            if key.startswith("saved_lead_"):
                del st.session_state[key]

        try:

            with st.spinner(
                "X-TRIAD is planning and executing your research..."
            ):
                response = run_agent(user_request)

            st.session_state["research_response"] = response

            try:

                history_id = save_research_history(
                    user_request,
                    response,
                )

                st.session_state["research_history_id"] = history_id

            # Keep successful research even if history persistence fails.
            except Exception as exc:  # noqa: BLE001

                st.session_state["research_history_error"] = str(exc)

        # Final UI boundary: report unexpected save failures to the user.
        except Exception as exc:  # noqa: BLE001

            st.session_state["research_error"] = str(exc)

    if st.session_state.get("research_error"):

        st.error(
            "Research could not be completed: "
            f"{st.session_state['research_error']}"
        )

    if st.session_state.get("research_history_error"):

        st.warning(
            "Research completed, but its history record "
            "could not be saved: "
            f"{st.session_state['research_history_error']}"
        )

    response = st.session_state.get("research_response")

    if response:

        st.divider()

        st.subheader("Research Execution Summary")

        status = response["status"]

        if status == "completed":
            st.success("Research completed successfully.")

        elif status == "partial":
            st.warning("Research completed with some failures.")

        else:
            st.error("Research execution failed.")

        history_id = st.session_state.get("research_history_id")

        if history_id:
            st.caption(
                f"Research History Record: #{history_id}"
            )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Candidates Found",
            response["total_candidates"],
        )

        col2.metric(
            "Successfully Researched",
            response["successful_research"],
        )

        col3.metric(
            "Failed Research",
            response["failed_research"],
        )

        st.divider()

        st.subheader("AI-Generated Research Plan")

        plan = response["research_plan"]

        st.write(
            f"**Industry:** {plan.industry or 'Not specified'}"
        )

        st.write(
            f"**Business Type:** "
            f"{plan.business_type or 'Not specified'}"
        )

        st.write(
            f"**Location:** {plan.location or 'Not specified'}"
        )

        st.write(
            f"**Keywords:** "
            f"{', '.join(plan.keywords) or 'None'}"
        )

        st.write(
            f"**Maximum Results:** {plan.max_results}"
        )

        st.info(
            "Your research results are available in the "
            "Business Results section."
        )

