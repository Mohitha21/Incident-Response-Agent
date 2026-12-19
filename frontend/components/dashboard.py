from collections import Counter
from datetime import date, datetime, timedelta
from html import escape

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components.branding import logo_image


SEVERITY_ORDER = ("Critical", "High", "Medium", "Low")
SEVERITY_COLORS = {
    "Critical": "#b5475a",
    "High": "#d28a3f",
    "Medium": "#3e78a8",
    "Low": "#4c8b73",
    "Other": "#8a95a5",
}
STATUS_ORDER = ("Open", "In Progress", "Resolved", "Closed")
STATUS_COLORS = {
    "Open": "#c65353",
    "In Progress": "#d28a3f",
    "Resolved": "#4c8b73",
    "Closed": "#526983",
    "Other": "#8a95a5",
}
NAVY = "#1b3555"
BLUE = "#3e78a8"
GRID = "#e7edf3"
FONT = "Manrope, Aptos, Segoe UI, sans-serif"


def _navigate_to(page: str) -> None:
    st.session_state["navigation"] = page


def _normalize_severity(value: object) -> str:
    normalized = str(value or "").strip().casefold()
    return next(
        (severity for severity in SEVERITY_ORDER if severity.casefold() == normalized),
        "Other",
    )


def _normalize_status(value: object) -> str:
    normalized = str(value or "").strip().casefold()
    if normalized in {"open"}:
        return "Open"
    if normalized in {"investigating", "in progress", "pending"}:
        return "In Progress"
    if normalized == "resolved":
        return "Resolved"
    if normalized == "closed":
        return "Closed"
    return "Other"


def _build_trend_frame(incidents: list[dict], days: int, today: date) -> pd.DataFrame:
    start = today - timedelta(days=days - 1)
    daily_counts = Counter()
    for incident in incidents:
        timestamp = pd.to_datetime(incident.get("reported_at"), errors="coerce", utc=True)
        if pd.isna(timestamp):
            continue
        incident_day = timestamp.date()
        if start <= incident_day <= today:
            daily_counts[incident_day] += 1

    date_range = pd.date_range(start=start, end=today, freq="D")
    return pd.DataFrame(
        {
            "Date": date_range,
            "Incidents": [daily_counts.get(day.date(), 0) for day in date_range],
        }
    )


def _build_trend_figure(frame: pd.DataFrame) -> go.Figure:
    figure = go.Figure(
        go.Scatter(
            x=frame["Date"],
            y=frame["Incidents"],
            mode="lines+markers",
            line=dict(color=NAVY, width=3, shape="spline"),
            marker=dict(color=BLUE, size=7, line=dict(color="#ffffff", width=2)),
            fill="tozeroy",
            fillcolor="rgba(62, 120, 168, 0.10)",
            hovertemplate="<b>%{x|%a, %b %d}</b><br>Incidents: %{y}<extra></extra>",
        )
    )
    figure.update_layout(
        height=330,
        margin=dict(l=12, r=16, t=16, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color="#58677a", size=12),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#dbe3eb", font=dict(color="#1b3555", family=FONT)),
    )
    figure.update_xaxes(
        title="Date",
        showgrid=False,
        linecolor=GRID,
        tickformat="%b %d",
        nticks=8,
    )
    figure.update_yaxes(
        title="Incidents reported",
        showgrid=True,
        gridcolor=GRID,
        zeroline=False,
        rangemode="tozero",
        dtick=1,
    )
    return figure


def _build_horizontal_bar(
    frame: pd.DataFrame,
    *,
    label_column: str,
    color: str,
    height: int,
) -> go.Figure:
    figure = px.bar(
        frame,
        x="Incidents",
        y=label_column,
        orientation="h",
        text="Incidents",
        color_discrete_sequence=[color],
    )
    figure.update_traces(
        marker=dict(color=color, line=dict(color="#ffffff", width=1)),
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>Incidents: %{x}<extra></extra>",
    )
    figure.update_layout(
        height=height,
        showlegend=False,
        margin=dict(l=8, r=36, t=14, b=42),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color="#58677a", size=12),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#dbe3eb", font=dict(color="#1b3555", family=FONT)),
        bargap=0.36,
    )
    figure.update_xaxes(
        title="Number of incidents",
        showgrid=True,
        gridcolor=GRID,
        zeroline=False,
        rangemode="tozero",
        dtick=1,
    )
    figure.update_yaxes(title=None, showgrid=False, autorange="reversed")
    return figure


def _build_donut_chart(
    labels: list[str],
    counts: Counter,
    colors: dict[str, str],
    total: int,
    display_labels: dict[str, str] | None = None,
) -> go.Figure:
    display_labels = display_labels or {}
    legend_labels = [
        f"{display_labels.get(label, label)}  ·  {counts[label]}  ·  "
        f"{counts[label] / total * 100:.0f}%"
        if total
        else f"{display_labels.get(label, label)}  ·  0  ·  0%"
        for label in labels
    ]
    figure = go.Figure(
        go.Pie(
            labels=legend_labels,
            values=[counts[label] for label in labels],
            hole=0.68,
            sort=False,
            marker=dict(
                colors=[colors.get(label, colors["Other"]) for label in labels],
                line=dict(color="#ffffff", width=3),
            ),
            textinfo="none",
            customdata=[label for label in labels],
            hovertemplate="<b>%{customdata}</b><br>Incidents: %{value}<br>Share: %{percent}<extra></extra>",
        )
    )
    figure.update_layout(
        height=310,
        showlegend=True,
        margin=dict(l=12, r=12, t=8, b=48),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color="#58677a", size=12),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor="#dbe3eb", font=dict(color="#1b3555", family=FONT)),
        legend=dict(
            orientation="h",
            y=-0.12,
            x=0.5,
            xanchor="center",
            yanchor="top",
            font=dict(family=FONT, size=11),
            itemwidth=30,
        ),
        annotations=[
            dict(
                text=f"<b>{total}</b><br><span style='font-size:11px'>incidents</span>",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(family=FONT, size=21, color=NAVY),
            )
        ],
    )
    return figure


def _render_chart_heading(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="dashboard-chart-heading">
            <div class="dashboard-chart-title">{escape(title)}</div>
            <div class="dashboard-chart-subtitle">{escape(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_donut_legend(
    labels: list[str],
    counts: Counter,
    colors: dict[str, str],
    total: int,
    display_labels: dict[str, str] | None = None,
) -> None:
    display_labels = display_labels or {}
    entries = []
    for label in labels:
        count = counts[label]
        percentage = count / total * 100 if total else 0
        entries.append(
            f"""
            <div class="dashboard-donut-legend-item">
                <span class="dashboard-donut-swatch" style="background:{colors.get(label, colors['Other'])}"></span>
                <span class="dashboard-donut-label">{escape(display_labels.get(label, label))}</span>
                <strong>{count}</strong>
                <small>{percentage:.0f}%</small>
            </div>
            """
        )
    st.markdown(
        f'<div class="dashboard-donut-legend">{"".join(entries)}</div>',
        unsafe_allow_html=True,
    )


def render_dashboard(incidents: list[dict]) -> None:
    today = datetime.now().strftime("%A, %B %d, %Y")
    st.markdown(
        f"""
        <div class="dashboard-hero">
            <div class="hero-copy">
                <div class="hero-kicker"><span class="hero-live-dot"></span> IT OPERATIONS COMMAND CENTER</div>
                <h1>AI-Powered IT Incident<br>Management System</h1>
                <p>See reported incidents, their current status, and the next response step in one place.</p>
                <div class="hero-meta"><span class="hero-status-dot"></span> Incident response workspace <span class="hero-meta-divider">·</span> {today}</div>
            </div>
            <div class="hero-orbit orbit-one"></div>
            <div class="hero-orbit orbit-two"></div>
            <div class="hero-orbit orbit-three"></div>
            <div class="hero-shield">{logo_image("brand-icon hero-logo")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    hero_actions = st.columns([1.5, 1, 5])
    with hero_actions[0]:
        st.button(
            "＋  Report an incident",
            type="primary",
            width="stretch",
            key="dashboard_report_incident",
            on_click=_navigate_to,
            args=("Report Incident",),
        )
    with hero_actions[1]:
        st.button(
            "View incident history",
            width="stretch",
            key="dashboard_view_history",
            on_click=_navigate_to,
            args=("Incident History",),
        )

    total = len(incidents)
    resolved = sum(item["status"] == "Resolved" for item in incidents)
    pending = sum(item["status"] != "Resolved" for item in incidents)
    critical = sum(item["severity"] == "Critical" for item in incidents)
    metric_columns = st.columns(4)
    metrics = [
        ("Total incidents", total, "Across all reported events", "◫", "blue"),
        ("Resolved", resolved, f"{(resolved / total * 100):.0f}% resolution rate" if total else "No incidents yet", "✓", "green"),
        ("Pending", pending, "Awaiting investigation or action", "◷", "amber"),
        ("Critical", critical, "Requires immediate attention", "!", "red"),
    ]
    for column, (label, value, caption, icon, tone) in zip(metric_columns, metrics):
        with column:
            st.markdown(
                f"""
                <div class="metric-card dashboard-metric">
                    <div class="metric-top"><span>{label}</span><span class="metric-icon {tone}">{icon}</span></div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-caption">{caption}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with st.container(key="dashboard-charts"):
        st.markdown(
            '<div class="dashboard-chart-section-heading">Incident analytics</div>'
            '<div class="dashboard-chart-section-subtitle">Explore severity, trends, status, categories, and affected systems.</div>',
            unsafe_allow_html=True,
        )

        severity_column, trend_column = st.columns([1, 1.2], gap="large")
        with severity_column:
            with st.container(border=True, key="dashboard-severity-chart-card"):
                _render_chart_heading(
                    "Incident Severity Distribution",
                    "Incident count and share by priority",
                )
                severity_counts = Counter({severity: 0 for severity in SEVERITY_ORDER})
                for incident in incidents:
                    severity_counts[_normalize_severity(incident.get("severity"))] += 1
                severity_labels = list(SEVERITY_ORDER)
                if severity_counts["Other"]:
                    severity_labels.append("Other")
                if incidents:
                    severity_figure = _build_donut_chart(
                        severity_labels,
                        severity_counts,
                        SEVERITY_COLORS,
                        total,
                        display_labels={"Critical": "Crit.", "Medium": "Med."},
                    )
                    st.plotly_chart(
                        severity_figure,
                        width="stretch",
                        config={"displayModeBar": False, "responsive": True},
                        key="dashboard_severity_distribution",
                    )
                else:
                    st.info("Severity data will appear when incidents are reported.")

        with trend_column:
            with st.container(border=True, key="dashboard-trend-chart-card"):
                _render_chart_heading(
                    "Incident Trends Over Time",
                    "Daily incidents reported during the selected period",
                )
                selected_days = st.radio(
                    "Trend range",
                    (7, 30),
                    format_func=lambda days: f"Last {days} days",
                    horizontal=True,
                    key="dashboard_trend_period",
                )
                trend_frame = _build_trend_frame(incidents, selected_days, date.today())
                trend_figure = _build_trend_figure(trend_frame)
                st.plotly_chart(
                    trend_figure,
                    width="stretch",
                    config={"displayModeBar": False, "responsive": True},
                    key="dashboard_incident_trends",
                )
                if not int(trend_frame["Incidents"].sum()):
                    st.caption(f"No incidents were reported in the last {selected_days} days.")

        category_column, status_column = st.columns(2, gap="large")
        with category_column:
            with st.container(border=True, key="dashboard-category-chart-card"):
                _render_chart_heading(
                    "Incidents by Category",
                    "Incident volume across service areas",
                )
                category_counts = Counter(
                    str(incident.get("category") or "Uncategorized")
                    for incident in incidents
                )
                category_frame = pd.DataFrame(
                    [
                        {"Category": category, "Incidents": count}
                        for category, count in sorted(
                            category_counts.items(),
                            key=lambda item: (-item[1], item[0]),
                        )
                    ]
                )
                if not category_frame.empty:
                    category_figure = _build_horizontal_bar(
                        category_frame,
                        label_column="Category",
                        color=NAVY,
                        height=max(250, 42 * len(category_frame)),
                    )
                    st.plotly_chart(
                        category_figure,
                        width="stretch",
                        config={"displayModeBar": False, "responsive": True},
                        key="dashboard_category_distribution",
                    )
                else:
                    st.info("Category data will appear when incidents are reported.")

        with status_column:
            with st.container(border=True, key="dashboard-status-chart-card"):
                _render_chart_heading(
                    "Incident Status Overview",
                    "Open, in-progress, resolved, and closed incidents",
                )
                status_counts = Counter({status: 0 for status in STATUS_ORDER})
                for incident in incidents:
                    status_counts[_normalize_status(incident.get("status"))] += 1
                status_labels = list(STATUS_ORDER)
                if status_counts["Other"]:
                    status_labels.append("Other")
                if incidents:
                    status_figure = _build_donut_chart(
                        status_labels,
                        status_counts,
                        STATUS_COLORS,
                        total,
                    )
                    st.plotly_chart(
                        status_figure,
                        width="stretch",
                        config={"displayModeBar": False, "responsive": True},
                        key="dashboard_status_distribution",
                    )
                else:
                    st.info("Status data will appear when incidents are reported.")

        with st.container(border=True, key="dashboard-systems-chart-card"):
            _render_chart_heading(
                "Top Affected Systems",
                "Systems with the highest number of reported incidents",
            )
            system_counts = Counter(
                str(incident.get("system") or "Not specified")
                for incident in incidents
            )
            systems_frame = pd.DataFrame(
                [
                    {"System": system, "Incidents": count}
                    for system, count in sorted(
                        system_counts.items(),
                        key=lambda item: (-item[1], item[0]),
                    )[:5]
                ]
            )
            if not systems_frame.empty:
                systems_figure = _build_horizontal_bar(
                    systems_frame,
                    label_column="System",
                    color=BLUE,
                    height=max(245, 44 * len(systems_frame)),
                )
                st.plotly_chart(
                    systems_figure,
                    width="stretch",
                    config={"displayModeBar": False, "responsive": True},
                    key="dashboard_top_affected_systems",
                )
            else:
                st.info("Affected-system data will appear when incidents are reported.")

    activity_title, activity_caption = st.columns([3, 2])
    with activity_title:
        st.markdown('<div class="section-heading activity-heading">Recent incident activity</div>', unsafe_allow_html=True)
    with activity_caption:
        st.markdown('<div class="activity-caption">Latest updates from your environment</div>', unsafe_allow_html=True)
    recent = sorted(incidents, key=lambda item: item["reported_at"], reverse=True)[:5]
    if recent:
        frame = pd.DataFrame(
            [
                {
                    "Incident": item["title"],
                    "Category": item["category"],
                    "Severity": item["severity"],
                    "Status": item["status"],
                    "Reported": item["reported_at"],
                }
                for item in recent
            ]
        )
        st.dataframe(frame, hide_index=True, width="stretch", height=230)
    else:
        st.info("No incidents have been reported yet.")
