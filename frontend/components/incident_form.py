from datetime import date, datetime, time
from uuid import uuid4

import streamlit as st


CATEGORIES = ("Network", "Database", "Server", "Application", "Security", "Hardware")
SEVERITIES = ("Low", "Medium", "High", "Critical")


def _open_incident_history() -> None:
    st.session_state["navigation"] = "Incident History"


def render_incident_form(incidents: list[dict]) -> None:
    st.markdown('<div class="eyebrow">INCIDENT INTAKE</div>', unsafe_allow_html=True)
    st.title("Report an incident")
    st.markdown(
        '<p class="page-subtitle">Capture the details your team needs to investigate and resolve the issue.</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="form-note"><span class="note-icon">i</span><span>Provide as much context as possible. You can include logs and error details to help accelerate investigation.</span></div>',
        unsafe_allow_html=True,
    )

    with st.form("incident_submission_form", clear_on_submit=False):
        st.markdown("#### Incident details")
        title = st.text_input("Incident title *", placeholder="e.g. Checkout service returning 503 errors")
        category_col, severity_col = st.columns(2)
        with category_col:
            category = st.selectbox("Category *", CATEGORIES)
        with severity_col:
            severity = st.selectbox("Severity *", SEVERITIES, index=1)
        description = st.text_area(
            "Incident description *",
            placeholder="Describe what is happening, who is affected, and when it started…",
            height=120,
        )
        logs = st.text_area(
            "Error message or logs",
            placeholder="Paste relevant error messages, stack traces, or log excerpts…",
            height=100,
        )
        system = st.text_input("Affected system", placeholder="e.g. payments-api / production")
        date_col, time_col = st.columns(2)
        with date_col:
            incident_date = st.date_input("Incident date", value=date.today())
        with time_col:
            incident_time = st.time_input("Incident time", value=time())
        submitted = st.form_submit_button("Submit incident  →", type="primary", width="stretch")

    if submitted:
        missing = []
        if not title.strip():
            missing.append("incident title")
        if not description.strip():
            missing.append("incident description")
        if missing:
            st.error("Please provide the " + " and ".join(missing) + ".")
            return

        record = {
            "id": f"INC-{uuid4().hex[:6].upper()}",
            "title": title.strip(),
            "category": category,
            "severity": severity,
            "status": "Open",
            "reported_at": datetime.combine(incident_date, incident_time).strftime("%Y-%m-%d %H:%M"),
            "description": description.strip(),
            "error_logs": logs.strip(),
            "system": system.strip() or "Not specified",
            "root_cause": "Pending investigation",
            "resolution": "—",
        }
        incidents.insert(0, record)
        st.session_state["last_submitted_incident"] = record
        st.success(f"Incident {record['id']} was submitted successfully.")
        st.caption("The submitted record is now available in Incident History and in the frontend session state.")

    last_submitted = st.session_state.get("last_submitted_incident")
    if last_submitted:
        with st.expander("View most recently submitted incident", expanded=False):
            st.write(f"**{last_submitted['id']} · {last_submitted['title']}**")
            st.write(
                f"{last_submitted['category']} · {last_submitted['severity']} · "
                f"{last_submitted['reported_at']}"
            )
            st.write(last_submitted["description"])
        st.button(
            "View incident history",
            key="submitted_incident_view_history",
            on_click=_open_incident_history,
        )
