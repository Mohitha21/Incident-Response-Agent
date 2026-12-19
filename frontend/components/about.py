import streamlit as st

from components.branding import logo_image


def _navigate_to(page: str) -> None:
    st.session_state["navigation"] = page


def render_about() -> None:
    st.markdown('<div class="eyebrow">PRODUCT OVERVIEW</div>', unsafe_allow_html=True)
    st.title("About IncidentIQ")
    st.markdown(
        '<p class="page-subtitle">A clearer, more consistent way to understand and respond to IT incidents.</p>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <section class="about-hero">
            <div class="about-hero-mark">{logo_image("brand-icon about-logo")}</div>
            <div>
                <div class="about-kicker">IT OPERATIONS · INCIDENT RESPONSE</div>
                <h2>Turn incident signals into a more confident response.</h2>
                <p>IncidentIQ brings incident reporting, investigation context, and practical response guidance into one focused workspace.</p>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-heading">What you can do</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-hint">A single workspace for the incident response lifecycle.</div>',
        unsafe_allow_html=True,
    )
    feature_columns = st.columns(3)
    features = [
        (
            "01",
            "Capture incidents",
            "Record the affected system, category, severity, symptoms, and supporting error details in a consistent format.",
        ),
        (
            "02",
            "Review analysis",
            "Present incident summaries, potential root causes, and recommended next steps when analysis results are available.",
        ),
        (
            "03",
            "Reuse knowledge",
            "Make similar past incidents and successful resolutions easy to review as a foundation for organizational learning.",
        ),
    ]
    for column, (number, title, description) in zip(feature_columns, features):
        with column:
            st.markdown(
                f"""
                <article class="about-feature-card">
                    <div class="about-feature-number">{number}</div>
                    <h3>{title}</h3>
                    <p>{description}</p>
                </article>
                """,
                unsafe_allow_html=True,
            )

    st.markdown('<div class="section-heading">Designed around your workflow</div>', unsafe_allow_html=True)
    steps = st.columns(4)
    workflow = [
        ("01", "Report", "Capture the issue and its impact."),
        ("02", "Investigate", "Review analysis and relevant context."),
        ("03", "Resolve", "Follow practical troubleshooting guidance."),
        ("04", "Learn", "Keep useful resolution knowledge visible."),
    ]
    for column, (number, title, description) in zip(steps, workflow):
        with column:
            st.markdown(
                f"""
                <div class="about-workflow-step">
                    <span>{number}</span>
                    <strong>{title}</strong>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown('<div class="section-heading">About this demo</div>', unsafe_allow_html=True)
    st.info(
        "This is a frontend demonstration. Sample incidents and analysis are shown until a backend is connected. "
        "AI analysis, account authentication, and Hindsight Memory retrieval are not performed by this frontend."
    )

    action_columns = st.columns([1.2, 1.2, 4])
    with action_columns[0]:
        st.button(
            "Open dashboard",
            type="primary",
            width="stretch",
            key="about_open_dashboard",
            on_click=_navigate_to,
            args=("Dashboard",),
        )
    with action_columns[1]:
        st.button(
            "Report an incident",
            width="stretch",
            key="about_report_incident",
            on_click=_navigate_to,
            args=("Report Incident",),
        )
