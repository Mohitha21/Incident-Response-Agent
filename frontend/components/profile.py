from collections.abc import Mapping
from html import escape

import streamlit as st

from components.auth_adapter import get_user_profile


def _open_dashboard() -> None:
    st.session_state["navigation"] = "Dashboard"


def render_profile(username: str | None, accounts: Mapping[str, dict[str, str]]) -> None:
    st.markdown('<div class="eyebrow">ACCOUNT</div>', unsafe_allow_html=True)
    st.title("Profile & account")
    st.markdown(
        '<p class="page-subtitle">Review your identity and account details for this IncidentIQ session.</p>',
        unsafe_allow_html=True,
    )

    profile = get_user_profile(username, accounts)
    if profile is None:
        st.warning("Profile details are unavailable for this session. Please sign out and sign in again.")
        return

    full_name = profile["full_name"]
    initials = "".join(part[0] for part in full_name.split()[:2]).upper() or "IQ"
    st.markdown(
        f"""
        <section class="profile-hero">
            <div class="profile-avatar">{escape(initials)}</div>
            <div class="profile-identity">
                <div class="profile-kicker">PROFILE OVERVIEW</div>
                <h2>{escape(full_name)}</h2>
                <p>{escape(profile["email"])}</p>
            </div>
            <div class="profile-status"><span></span> Signed in</div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    details_column, account_column = st.columns([1.35, 0.9], gap="large")
    with details_column:
        st.markdown('<div class="section-heading">Personal details</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-hint">Contact information associated with this account.</div>',
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="profile-detail-row"><span>Full name</span><strong>{escape(profile["full_name"])}</strong></div>
                <div class="profile-detail-row"><span>Email address</span><strong>{escape(profile["email"])}</strong></div>
                <div class="profile-detail-row"><span>Phone number</span><strong>{escape(profile["phone"])}</strong></div>
                """,
                unsafe_allow_html=True,
            )

    with account_column:
        st.markdown('<div class="section-heading">Account overview</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-hint">Access and data-storage information.</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <section class="profile-account-panel">
                <div class="profile-account-label">ACCOUNT TYPE</div>
                <strong>{escape(profile["account_type"])}</strong>
                <div class="profile-account-divider"></div>
                <div class="profile-account-label">DATA RETENTION</div>
                <strong>Current session only</strong>
                <p>This frontend demo does not permanently save profile changes.</p>
            </section>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="profile-privacy-note"><strong>Privacy note</strong><span>Your password and password hash are never displayed here. Profile details are read-only in this demo.</span></div>',
        unsafe_allow_html=True,
    )
    st.button(
        "Return to dashboard",
        type="primary",
        key="profile_return_dashboard",
        on_click=_open_dashboard,
    )
