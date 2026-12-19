import streamlit as st

from components.branding import render_brand_lockup


PAGES = (
    "Dashboard",
    "Report Incident",
    "AI Analysis",
    "Similar Incidents",
    "Incident History",
    "Troubleshooting",
    "About",
    "Profile",
)


def render_sidebar() -> str:
    with st.sidebar:
        render_brand_lockup()
        st.markdown('<div class="sidebar-section-label">NAVIGATION</div>', unsafe_allow_html=True)
        selected = st.radio(
            "Workspace navigation",
            PAGES,
            key="navigation",
            label_visibility="collapsed",
            format_func=lambda page: {
                "Dashboard": "◫   Dashboard",
                "Report Incident": "＋   Report Incident",
                "AI Analysis": "✳   AI Analysis",
                "Similar Incidents": "◎   Similar Incidents",
                "Incident History": "▤   Incident History",
                "Troubleshooting": "⌁   Troubleshooting",
                "About": "ⓘ   About",
                "Profile": "◉   Profile",
            }[page],
        )
        username = st.session_state.get("auth_username")
        if username:
            st.caption(f"Signed in as {username}")
        if st.button("Sign out", key="sidebar_sign_out", width="stretch"):
            st.session_state["is_authenticated"] = False
            st.session_state["auth_username"] = None
            st.rerun()
        st.markdown(
            """
            <div class="sidebar-footer">
                <div class="online-dot"></div>
                <div><strong>Demo workspace active</strong><br><span>Sample data · session only</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    return selected
