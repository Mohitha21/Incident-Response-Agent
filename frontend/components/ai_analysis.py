from html import escape

import streamlit as st


def render_ai_analysis(analysis: dict) -> None:
    st.markdown('<div class="eyebrow">INTELLIGENCE</div>', unsafe_allow_html=True)
    st.title("AI incident analysis")
    st.markdown(
        '<p class="page-subtitle">A structured view of the incident assessment and recommended response.</p>',
        unsafe_allow_html=True,
    )
    if not analysis:
        st.info("Analysis results will appear here when provided by the connected backend.")
        return

    header_col, confidence_col = st.columns([4, 1])
    with header_col:
        st.markdown(f"### {analysis.get('incident_title', 'Incident assessment')}")
        st.caption(analysis.get("incident_id", "Sample analysis · connect a backend to show live results"))
    with confidence_col:
        confidence = analysis.get("confidence_score")
        if confidence is not None:
            st.metric("Confidence", f"{float(confidence):.0%}")

    st.markdown('<div class="section-heading">Incident summary</div>', unsafe_allow_html=True)
    summary = escape(str(analysis.get("summary", "No summary is available yet.")))
    st.markdown(f'<div class="content-card">{summary}</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-heading">Identified root cause</div>', unsafe_allow_html=True)
    root_cause = escape(str(analysis.get("root_cause", "Root cause has not been identified yet.")))
    st.markdown(
        f'<div class="root-cause-card"><span class="root-cause-mark">◎</span><div>{root_cause}</div></div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns(2)
    with left:
        st.markdown('<div class="section-heading">Possible reasons</div>', unsafe_allow_html=True)
        reasons = analysis.get("possible_reasons", [])
        if reasons:
            for reason in reasons:
                st.markdown(f"- {reason}")
        else:
            st.caption("No possible reasons provided.")
    with right:
        st.markdown('<div class="section-heading">Troubleshooting steps</div>', unsafe_allow_html=True)
        steps = analysis.get("troubleshooting_steps", [])
        if steps:
            for index, step in enumerate(steps, 1):
                st.markdown(f"**{index}.** {step}")
        else:
            st.caption("No troubleshooting steps provided.")

    st.markdown('<div class="section-heading">Recommended solution</div>', unsafe_allow_html=True)
    solution = escape(str(analysis.get("recommended_solution", "No recommended solution is available yet.")))
    st.markdown(f'<div class="solution-card">{solution}</div>', unsafe_allow_html=True)
    st.caption("Analysis content is illustrative sample data until connected to your backend.")
