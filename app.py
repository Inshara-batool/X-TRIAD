import streamlit as st

from database.connection import initialize_database
from ui.dashboard import render_dashboard
from ui.leads import render_leads
from ui.reports import render_reports
from ui.research import render_research
from ui.results import render_results

# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="X-TRIAD | Business Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

initialize_database()


# ==========================================
# GLOBAL DESIGN SYSTEM
# ==========================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #070708;
        color: #E9E5DC;
    }

    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    [data-testid="stSidebar"] {
        background-color: #0C0D0F;
        border-right: 1px solid #29251D;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }

    h1, h2, h3 {
        color: #E9E5DC !important;
    }

    p, label, span {
        color: #A9A69F;
    }

    [data-testid="stSidebar"] .stRadio label {
        color: #C5C0B5;
        font-size: 15px;
        padding: 5px 0;
    }

    [data-testid="stSidebar"] .stRadio label:hover {
        color: #B8A078;
    }

    .stButton > button {
        background-color: #80652F;
        color: #F2E8D5;
        border: 1px solid #A18449;
        border-radius: 7px;
        padding: 0.55rem 1.2rem;
        font-weight: 600;
        transition: 0.2s ease;
    }

    .stButton > button:hover {
        background-color: #A18449;
        border-color: #B8A078;
        color: #070708;
    }

    .stTextInput input,
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] {
        background-color: #141518;
        color: #E9E5DC;
        border-color: #39342A;
    }

    [data-testid="stMetric"] {
        background-color: #0C0D0F;
        border: 1px solid #29251D;
        border-radius: 10px;
        padding: 18px;
    }

    [data-testid="stMetricValue"] {
        color: #B8A078;
    }

    hr {
        border-color: #29251D;
    }

    #MainMenu,
    footer {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# SIDEBAR BRANDING AND NAVIGATION
# ==========================================

with st.sidebar:

    st.markdown(
        """
        <div style="padding: 8px 0 22px 0;">
            <div style="
                font-size: 31px;
                font-weight: 800;
                letter-spacing: 3px;
                color: #B8A078;
            ">
                X-TRIAD
            </div>

            <div style="
                font-size: 10px;
                letter-spacing: 2px;
                color: #817B70;
                margin-top: 7px;
            ">
                BUSINESS DEVELOPMENT
                <br>
                INTELLIGENCE
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown("##### WORKSPACE")

    selected_page = st.radio(
        "Application Navigation",
        [
            "Dashboard",
            "AI Research",
            "Business Results",
            "Lead Database",
            "Research History",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    st.caption("HADES · EXECUTIVE DARK GOLD")
    st.caption("X-TRIAD Intelligence System")


# ==========================================
# PAGE ROUTING
# ==========================================

if selected_page == "Dashboard":

    render_dashboard()

elif selected_page == "AI Research":

    render_research()

elif selected_page == "Business Results":

    render_results()


elif selected_page == "Lead Database":

    render_leads()

elif selected_page == "Research History":

    render_reports()
