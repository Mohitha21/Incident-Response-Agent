import streamlit as st

from components.backend_adapter import get_similar_incidents
from data.sample_data import SAMPLE_SIMILAR_INCIDENTS


def render_similar_incidents(state) -> None:
    st.markdown('<div class="eyebrow">HISTORICAL CONTEXT</div>', unsafe_allow_html=True)
    st.title("Similar incidents")
    st.markdown(
        '<p class="page-subtitle">Explore related historical incidents and the solutions that worked.</p>',
        unsafe_allow_html=True,
    )
    matches = get_similar_incidents(state)
    using_sample_data = matches is None
    matches = SAMPLE_SIMILAR_INCIDENTS if using_sample_data else matches
    if not matches:
        st.info("No similar incidents were returned.")
        return

    if using_sample_data:
        st.info("Showing sample matches. Backend-provided results will appear here when connected.")
    for index, incident in enumerate(matches, 1):
        score = incident.get("similarity_score")
        score_label = f"{float(score):.0%} match" if score is not None else "Related incident"
        with st.container(border=True):
            top_col, score_col = st.columns([5, 1])
            with top_col:
                st.markdown(f"#### {index:02d} · {incident.get('title', 'Untitled incident')}")
            with score_col:
                st.markdown(f'<div class="similarity-pill">{score_label}</div>', unsafe_allow_html=True)
            st.markdown(f"**Description**  \n{incident.get('description', 'No description provided.')}")
            cause_col, solution_col = st.columns(2)
            with cause_col:
                st.markdown("**Identified root cause**")
                st.write(incident.get("root_cause", "Not provided"))
            with solution_col:
                st.markdown("**Previously successful solution**")
                st.write(incident.get("successful_solution", "Not provided"))
