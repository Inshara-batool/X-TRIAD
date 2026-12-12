
import sqlite3

import streamlit as st

from agent.orchestrator import approve_and_save_lead


def render_results():

    st.title("Business Results")

    st.caption(
        "Review, evaluate and approve businesses discovered "
        "through X-TRIAD's autonomous research."
    )

    st.divider()

    response = st.session_state.get("research_response")

    if not response:
        st.info(
            "No research results are available yet. "
            "Start a research mission first."
        )
        return

    results = response.get("results", [])

    if not results:
        st.warning("The research operation returned no candidates.")
        return

    completed = response.get("successful_research", 0)
    failed = response.get("failed_research", 0)

    st.subheader("Research Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Candidates", len(results))
    col2.metric("Successfully Analyzed", completed)
    col3.metric("Failed Research", failed)

    st.divider()

    st.subheader("Discovered Businesses")

    st.caption(
        f"Review the {len(results)} candidates below. "
        "Only approved businesses can enter your lead database."
    )

    for index, result in enumerate(results):

        candidate = result.get("candidate")
        website_info = result.get("website_information")
        analysis = result.get("analysis")

        if candidate is None:
            continue

        company_name = (
            analysis.company_name
            if analysis and analysis.company_name
            else candidate.company_name
        )

        with st.container(border=True):

            st.markdown(f"### {company_name}")

            status = result.get("status", "unknown")

            if status == "completed":
                st.success("Research completed")
            else:
                st.error(f"Research {status}")

                st.write(
                    result.get("error") or "Research failed."
                )
                continue

            # BUSINESS PROFILE

            st.markdown("#### Business Profile")

            col1, col2 = st.columns(2)

            with col1:
                st.caption("WEBSITE")

                if website_info:
                    st.write(str(website_info.final_url))
                elif candidate.website:
                    st.write(str(candidate.website))
                else:
                    st.write("Not available")

            with col2:
                st.caption("LOCATION")
                st.write(candidate.location or "Not specified")

            st.markdown("**Business Description**")

            st.write(
                candidate.description or "No description available."
            )

            st.markdown("**Original Search Query**")

            st.caption(candidate.search_query)

            if website_info:

                with st.expander("Website Information"):

                    st.markdown("**Page Title**")

                    st.write(
                        website_info.page_title or "Not available"
                    )

                    st.markdown("**Meta Description**")

                    st.write(
                        website_info.meta_description
                        or "No meta description available."
                    )

            # AI INTELLIGENCE

            st.divider()

            st.markdown("#### AI Intelligence")

            if analysis:

                col1, col2 = st.columns(2)

                with col1:
                    st.caption("IDENTIFIED INDUSTRY")
                    st.write(analysis.industry or "Not specified")

                with col2:
                    st.caption("IDENTIFIED SERVICES")

                    st.write(
                        ", ".join(analysis.services)
                        or "Not identified"
                    )

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Niche Relevance",
                        analysis.niche_relevance.title(),
                    )

                with col2:
                    st.metric(
                        "Lead Potential",
                        analysis.lead_potential.title(),
                    )

                st.markdown("**Relevance Reasoning**")

                st.write(analysis.relevance_reason)

                st.markdown("**Supporting Evidence**")

                if analysis.evidence:

                    for evidence in analysis.evidence:
                        st.markdown(f"- {evidence}")

                else:
                    st.caption(
                        "No supporting evidence was returned."
                    )

            else:

                st.warning("AI analysis is unavailable.")

            # RESEARCH SOURCES

            st.divider()

            st.markdown("#### Research Sources")

            st.markdown(
                f"[Original Search Source]({candidate.source_url})"
            )

            if website_info:

                st.markdown(
                    f"[Analyzed Website]({website_info.final_url})"
                )

                with st.expander("Extracted Website Content"):

                    st.markdown("**Website Headings**")

                    if website_info.headings:

                        for heading in website_info.headings:
                            st.markdown(f"- {heading}")

                    else:
                        st.caption("No headings extracted.")

                    st.markdown("**Extracted Website Text**")

                    st.text(website_info.page_text[:5000])

            # LEAD APPROVAL

            st.divider()

            st.markdown("#### Lead Approval")

            if not analysis or not analysis.is_business:

                st.warning(
                    "This candidate was not identified as a valid "
                    "business and cannot be saved."
                )

            elif not analysis.company_name:

                st.warning(
                    "A verified company name is unavailable. "
                    "This candidate cannot be saved."
                )

            elif not website_info:

                st.warning(
                    "Website extraction information is unavailable. "
                    "This candidate cannot be saved."
                )

            else:

                saved_key = f"saved_lead_{index}"

                if st.session_state.get(saved_key):

                    st.success(
                        "Lead saved successfully. "
                        f"Database ID: {st.session_state[saved_key]}"
                    )

                else:

                    st.caption(
                        "Review the business information before "
                        "approving it for your lead database."
                    )

                    if st.button(
                        f"Approve & Save {company_name}",
                        key=f"save_lead_{index}",
                        type="primary",
                    ):

                        try:

                            lead_id = approve_and_save_lead(
                                result,
                                user_approved=True,
                            )

                            st.session_state[saved_key] = lead_id

                            st.success(
                                "Lead saved successfully. "
                                f"Database ID: {lead_id}"
                            )

                        except sqlite3.IntegrityError:

                            st.warning(
                                "This business is already present "
                                "in your lead database."
                            )

                        except Exception as exc:  # noqa: BLE001

                            st.error(
                                f"Could not save this lead: {exc}"
                            )

