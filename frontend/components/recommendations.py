import streamlit as st

from components.backend_adapter import get_recommendations
from data.sample_data import SAMPLE_RECOMMENDATIONS


def render_recommendations(state) -> None:
    st.markdown('<div class="eyebrow">RESPONSE PLAYBOOK</div>', unsafe_allow_html=True)
    st.title("Troubleshooting recommendations")
    st.markdown(
        '<p class="page-subtitle">A practical response workflow for investigating and preventing IT incidents.</p>',
        unsafe_allow_html=True,
    )
    recommendations = get_recommendations(state)
    using_sample_data = recommendations is None
    recommendations = SAMPLE_RECOMMENDATIONS if using_sample_data else recommendations
    if using_sample_data:
        st.info("Showing sample guidance. Incident-specific recommendations can be supplied by your backend.")

    st.markdown('<div class="section-heading">Step-by-step troubleshooting</div>', unsafe_allow_html=True)
    for index, step in enumerate(recommendations.get("steps", []), 1):
        with st.container(border=True):
            number_col, text_col = st.columns([0.45, 8])
            with number_col:
                st.markdown(f'<div class="step-number">{index:02d}</div>', unsafe_allow_html=True)
            with text_col:
                st.markdown(f"**{step.get('title', 'Recommended action')}**")
                st.caption(step.get("description", ""))

    actions_col, prevention_col = st.columns(2)
    with actions_col:
        st.markdown('<div class="section-heading">Recommended actions</div>', unsafe_allow_html=True)
        for action in recommendations.get("actions", []):
            st.markdown(f"- {action}")
    with prevention_col:
        st.markdown('<div class="section-heading">Preventive measures</div>', unsafe_allow_html=True)
        for measure in recommendations.get("preventive_measures", []):
            st.markdown(f"- {measure}")
    st.markdown('<div class="section-heading">Operational best practices</div>', unsafe_allow_html=True)
    for practice in recommendations.get("best_practices", []):
        st.markdown(f"- {practice}")
