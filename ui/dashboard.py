
import streamlit as st

from database.operations import get_all_leads


def render_dashboard():

    st.title("Intelligence Dashboard")

    st.caption(
        "Your business development intelligence workspace."
    )

    st.divider()

    # Retrieve actual saved leads from SQLite
    leads = get_all_leads()

    total_saved = len(leads)

    high_potential = sum(
        1 for lead in leads
        if lead["lead_potential"] == "high"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            label="Total Saved Leads",
            value=total_saved,
        )

    with col2:
        st.metric(
            label="High-Potential Saved Leads",
            value=high_potential,
        )

    st.divider()

    st.subheader("Recently Saved Businesses")

    if not leads:

        st.info(
            "No businesses have been saved yet. "
            "Your approved leads will appear here."
        )

    else:

        for lead in leads[:5]:

            with st.container(border=True):

                st.markdown(
                    f"**{lead['company_name']}**"
                )

                if lead.get("website"):
                    st.write(
                        f"Website: {lead['website']}"
                    )

                st.caption(
                    f"Industry: {lead.get('industry') or 'Not specified'}"
                )

                st.caption(
                    f"Relevance: {lead['niche_relevance'].title()} "
                    f" | Lead Potential: "
                    f"{lead['lead_potential'].title()}"
                )

                st.caption(
                    f"Saved: {lead['created_at']}"
                )

    st.divider()

    st.caption(
        "X-TRIAD · Intelligence begins with research."
    )

