from pathlib import Path

import streamlit as st

from components.ai_analysis import render_ai_analysis
from components.about import render_about
from components.login import render_login
from components.backend_adapter import get_analysis_result
from components.dashboard import render_dashboard
from components.incident_form import render_incident_form
from components.incident_history import render_incident_history
from components.profile import render_profile
from components.recommendations import render_recommendations
from components.sidebar import render_sidebar
from components.similar_incidents import render_similar_incidents
from data.sample_data import SAMPLE_ANALYSIS, SAMPLE_INCIDENTS


ROOT = Path(__file__).parent

st.set_page_config(
    page_title="IncidentIQ | IT Operations",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_stylesheet() -> None:
    css_path = ROOT / "styles" / "style.css"
    st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def initialize_state() -> None:
    if "incidents" not in st.session_state:
        st.session_state["incidents"] = [incident.copy() for incident in SAMPLE_INCIDENTS]
    st.session_state.setdefault("last_submitted_incident", None)
    st.session_state.setdefault("backend_analysis", None)
    st.session_state.setdefault("backend_similar_incidents", None)
    st.session_state.setdefault("backend_recommendations", None)
    st.session_state.setdefault("is_authenticated", False)
    st.session_state.setdefault("auth_username", None)
    st.session_state.setdefault("demo_accounts", {})
    st.session_state.setdefault("auth_view", "signup")
    st.session_state.setdefault("login_success_notice", False)
    st.session_state.setdefault("signup_success_notice", False)


load_stylesheet()
initialize_state()

if not st.session_state["is_authenticated"]:
    render_login()
else:
    page = render_sidebar()
    if st.session_state.pop("login_success_notice", False):
        st.success("Login Successful!")

    if page == "Dashboard":
        render_dashboard(st.session_state["incidents"])
    elif page == "Report Incident":
        render_incident_form(st.session_state["incidents"])
    elif page == "AI Analysis":
        selected_id = st.session_state.get("selected_analysis_incident_id")
        analysis = get_analysis_result(st.session_state, selected_id) or SAMPLE_ANALYSIS
        render_ai_analysis(analysis)
    elif page == "Similar Incidents":
        render_similar_incidents(st.session_state)
    elif page == "Incident History":
        render_incident_history(st.session_state["incidents"])
    elif page == "Troubleshooting":
        render_recommendations(st.session_state)
    elif page == "About":
        render_about()
    elif page == "Profile":
        render_profile(
            st.session_state.get("auth_username"),
            st.session_state["demo_accounts"],
        )
