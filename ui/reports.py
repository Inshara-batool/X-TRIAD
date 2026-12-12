
import streamlit as st

from database.operations import get_research_history


def render_reports():

    st.title("Research History")

    st.caption(
        "Review previously executed X-TRIAD research missions "
        "and their recorded outcomes."
    )

    st.divider()

    history = get_research_history()

    total = len(history)

    completed = sum(
        record["status"] == "completed"
        for record in history
    )

    partial = sum(
        record["status"] == "partial"
        for record in history
    )

    failed = sum(
        record["status"] == "failed"
        for record in history
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Missions", total)
    col2.metric("Completed", completed)
    col3.metric("Partial", partial)
    col4.metric("Failed", failed)

    st.divider()

    if not history:
        st.info(
            "No research history is available yet. "
            "Completed research missions will appear here "
            "automatically."
        )
        return

    st.subheader("Previous Research Missions")

    status_filter = st.selectbox(
        "Filter by Execution Status",
        ["All", "completed", "partial", "failed"],
    )

    filtered_history = [
        record
        for record in history
        if (
            status_filter == "All"
            or record["status"] == status_filter
        )
    ]

    st.caption(
        f"Showing {len(filtered_history)} of {total} missions."
    )

    if not filtered_history:
        st.warning(
            "No research missions match this status filter."
        )
        return

    for record in filtered_history:

        status = record["status"]

        with st.container(border=True):

            st.markdown(
                f"### Research Mission #{record['id']}"
            )

            if status == "completed":
                st.success("Completed successfully.")
            elif status == "partial":
                st.warning("Completed with some failures.")
            else:
                st.error("Research execution failed.")

            st.caption(
                f"Executed: {record['created_at']}"
            )

            st.markdown("**Original Research Request**")
            st.write(record["user_request"])

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Candidates",
                record["total_candidates"],
            )

            col2.metric(
                "Successful",
                record["successful_research"],
            )

            col3.metric(
                "Failed",
                record["failed_research"],
            )

            with st.expander("View Mission Details"):

                st.markdown("**Generated Research Criteria**")

                st.write(
                    f"Industry: "
                    f"{record.get('industry') or 'Not specified'}"
                )

                st.write(
                    f"Business Type: "
                    f"{record.get('business_type') or 'Not specified'}"
                )

                st.write(
                    f"Location: "
                    f"{record.get('location') or 'Not specified'}"
                )

                st.write(
                    f"Keywords: "
                    f"{', '.join(record['keywords']) or 'None'}"
                )

                st.write(
                    f"Maximum Results: {record['max_results']}"
                )

                st.divider()

                st.markdown("**Discovered Business Summary**")

                summaries = record["results_summary"]

                if not summaries:
                    st.caption(
                        "No candidate summaries were recorded."
                    )

                for item in summaries:

                    st.markdown(
                        f"**{item['company_name']}**"
                    )

                    st.caption(
                        f"Status: {item['status'].title()} "
                        f"| Relevance: "
                        f"{(item.get('niche_relevance') or 'Unknown').title()} "
                        f"| Lead potential: "
                        f"{(item.get('lead_potential') or 'Unknown').title()}"
                    )

                    if item.get("source_url"):
                        st.markdown(
                            f"[Open Original Source]"
                            f"({item['source_url']})"
                        )

                    st.divider()


