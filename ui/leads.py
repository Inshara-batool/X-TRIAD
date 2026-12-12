
import streamlit as st

from database.operations import get_all_leads


def render_leads():

    st.title("Lead Database")

    st.caption(
        "Explore and manage businesses explicitly approved "
        "and saved by you."
    )

    st.divider()

    leads = get_all_leads()

    total = len(leads)

    high_potential = sum(
        lead["lead_potential"] == "high"
        for lead in leads
    )

    high_relevance = sum(
        lead["niche_relevance"] == "high"
        for lead in leads
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Saved Leads", total)
    col2.metric("High Potential", high_potential)
    col3.metric("High Relevance", high_relevance)

    st.divider()

    if not leads:
        st.info(
            "Your lead database is currently empty. "
            "Approve and save businesses from Business Results "
            "to build your database."
        )
        return

    st.subheader("Search and Filter")

    search_query = st.text_input(
        "Search saved businesses",
        placeholder="Company, industry, location or service...",
    ).strip().lower()

    relevance_options = [
        "All",
        "high",
        "medium",
        "low",
    ]

    potential_options = [
        "All",
        "high",
        "medium",
        "low",
    ]

    industries = sorted({
        lead["industry"]
        for lead in leads
        if lead.get("industry")
    })

    col1, col2, col3 = st.columns(3)

    with col1:
        relevance_filter = st.selectbox(
            "Niche Relevance",
            relevance_options,
        )

    with col2:
        potential_filter = st.selectbox(
            "Lead Potential",
            potential_options,
        )

    with col3:
        industry_options = ["All"] + industries

        industry_filter = st.selectbox(
            "Industry",
            industry_options,
        )

    filtered_leads = []

    for lead in leads:

        searchable_text = " ".join([
            lead.get("company_name") or "",
            lead.get("industry") or "",
            lead.get("location") or "",
            lead.get("description") or "",
            " ".join(lead.get("services", [])),
        ]).lower()

        if search_query and search_query not in searchable_text:
            continue

        if (
            relevance_filter != "All"
            and lead["niche_relevance"] != relevance_filter
        ):
            continue

        if (
            potential_filter != "All"
            and lead["lead_potential"] != potential_filter
        ):
            continue

        if (
            industry_filter != "All"
            and lead.get("industry") != industry_filter
        ):
            continue

        filtered_leads.append(lead)

    st.divider()

    st.subheader("Saved Businesses")

    st.caption(
        f"Showing {len(filtered_leads)} of {total} saved leads."
    )

    if not filtered_leads:
        st.warning(
            "No saved businesses match your search and filters."
        )
        return

    for lead in filtered_leads:

        with st.container(border=True):

            st.markdown(
                f"### {lead['company_name']}"
            )

            col1, col2 = st.columns(2)

            with col1:
                st.caption("INDUSTRY")
                st.write(lead.get("industry") or "Not specified")

            with col2:
                st.caption("LOCATION")
                st.write(lead.get("location") or "Not specified")

            st.caption(
                f"Niche relevance: "
                f"{lead['niche_relevance'].title()} "
                f" | Lead potential: "
                f"{lead['lead_potential'].title()}"
            )

            if lead.get("website"):
                st.markdown(
                    f"[Visit Company Website]({lead['website']})"
                )

            with st.expander("View Complete Lead Record"):

                st.markdown("**Business Description**")
                st.write(
                    lead.get("description") or "Not available."
                )

                st.markdown("**Services**")

                if lead["services"]:
                    for service in lead["services"]:
                        st.write(f"- {service}")
                else:
                    st.write("No services recorded.")

                st.markdown("**AI Relevance Analysis**")
                st.write(
                    lead.get("relevance_reason") or "Not available."
                )

                st.markdown("**Supporting Evidence**")

                if lead["evidence"]:
                    for evidence in lead["evidence"]:
                        st.write(f"- {evidence}")
                else:
                    st.write("No evidence recorded.")

                st.markdown("**Original Research Source**")

                if lead.get("source_url"):
                    st.markdown(
                        f"[Open Source]({lead['source_url']})"
                    )

                st.caption(
                    f"Database ID: {lead['id']} "
                    f"| Saved: {lead['created_at']}"
                )


