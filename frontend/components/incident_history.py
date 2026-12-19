import pandas as pd
import streamlit as st


def _clear_filters() -> None:
    st.session_state["history_search"] = ""
    st.session_state["history_category"] = "All categories"
    st.session_state["history_severity"] = "All severities"
    st.session_state["history_status"] = "All statuses"


def render_incident_history(incidents: list[dict]) -> None:
    st.markdown('<div class="eyebrow">RECORDS</div>', unsafe_allow_html=True)
    st.title("Incident history")
    st.markdown(
        '<p class="page-subtitle">Search, filter, and review incidents reported across your environment.</p>',
        unsafe_allow_html=True,
    )

    search_col, category_col, severity_col, status_col = st.columns([2, 1, 1, 1])
    with search_col:
        search = st.text_input(
            "Search incidents",
            placeholder="Search title, ID, or affected system…",
            help="Press Enter to apply your search.",
            key="history_search",
        )
    with category_col:
        categories = ["All categories"] + sorted({item["category"] for item in incidents})
        category = st.selectbox("Category", categories, key="history_category")
    with severity_col:
        severities = ["All severities"] + ["Critical", "High", "Medium", "Low"]
        severity = st.selectbox("Severity", severities, key="history_severity")
    with status_col:
        statuses = ["All statuses"] + sorted({item["status"] for item in incidents})
        status = st.selectbox("Status", statuses, key="history_status")

    filters_active = bool(search.strip()) or category != "All categories" or severity != "All severities" or status != "All statuses"
    st.button(
        "Clear filters",
        key="history_clear_filters",
        on_click=_clear_filters,
        disabled=not filters_active,
    )

    filtered = incidents
    if search.strip():
        term = search.strip().lower()
        filtered = [
            item
            for item in filtered
            if term in item["title"].lower()
            or term in item["id"].lower()
            or term in item.get("system", "").lower()
        ]
    if category != "All categories":
        filtered = [item for item in filtered if item["category"] == category]
    if severity != "All severities":
        filtered = [item for item in filtered if item["severity"] == severity]
    if status != "All statuses":
        filtered = [item for item in filtered if item["status"] == status]

    st.markdown(f'<div class="table-summary"><strong>{len(filtered)}</strong> incidents found</div>', unsafe_allow_html=True)
    if filtered:
        frame = pd.DataFrame(
            [
                {
                    "Incident ID": item["id"],
                    "Incident title": item["title"],
                    "Category": item["category"],
                    "Severity": item["severity"],
                    "Status": item["status"],
                    "Reported date": item["reported_at"],
                    "Resolution": item.get("resolution", "—"),
                }
                for item in filtered
            ]
        )
        st.dataframe(frame, hide_index=True, width="stretch", height=420)
        option_labels = {
            f"{item['id']} · {item['title']}": item for item in filtered
        }
        selected_label = st.selectbox("View incident details", list(option_labels), key="history_detail")
        selected = option_labels[selected_label]
        with st.expander("Incident details", expanded=True):
            st.markdown(f"**Description**  \n{selected.get('description', '—')}")
            detail_col, system_col = st.columns(2)
            with detail_col:
                st.markdown(f"**Affected system:** {selected.get('system', '—')}")
                st.markdown(f"**Root cause:** {selected.get('root_cause', '—')}")
            with system_col:
                st.markdown(f"**Resolution:** {selected.get('resolution', '—')}")
                if selected.get("error_logs"):
                    st.markdown("**Error logs**")
                    st.code(selected["error_logs"], language="text")
    else:
        st.info("No incidents match these filters. Try broadening your search or clearing the filters.")
