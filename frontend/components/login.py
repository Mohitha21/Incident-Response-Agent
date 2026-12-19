import re

import streamlit as st

from components.auth_adapter import (
    DEMO_PASSWORD,
    DEMO_USERNAME,
    PasswordResetNotConfiguredError,
    authenticate_user,
    register_user,
    request_password_reset,
)
from components.branding import render_brand_lockup


ILLUSTRATION = """
<svg class="auth-illustration" viewBox="0 0 360 270" role="img"
     aria-label="Secure account access illustration" xmlns="http://www.w3.org/2000/svg">
  <rect x="36" y="34" width="288" height="198" rx="22" fill="#F4F4F2"/>
  <rect x="62" y="58" width="236" height="150" rx="14" fill="#fff" stroke="#E4E4E1" stroke-width="2"/>
  <circle cx="180" cy="111" r="28" fill="#EBEBE8"/>
  <path d="M168 109a12 12 0 1 1 24 0v5h-24z" fill="#252525"/>
  <path d="M158 154c3-16 12-24 22-24s19 8 22 24" fill="#252525"/>
  <rect x="113" y="169" width="134" height="9" rx="4.5" fill="#E5E5E2"/>
  <rect x="135" y="186" width="90" height="7" rx="3.5" fill="#EFEFED"/>
  <circle cx="278" cy="65" r="30" fill="#181818"/>
  <rect x="265" y="63" width="26" height="20" rx="5" fill="#fff"/>
  <path d="M271 63v-5a7 7 0 0 1 14 0v5" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"/>
  <circle cx="54" cy="190" r="15" fill="#DFDFDC"/>
  <path d="m47 190 5 5 9-10" fill="none" stroke="#252525" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_PATTERN = re.compile(r"^[+0-9()\-\s]{7,20}$")


def _show_login() -> None:
    st.session_state["auth_view"] = "login"
    st.rerun()


def _show_signup() -> None:
    st.session_state["auth_view"] = "signup"
    st.rerun()


def _render_left_panel(view: str) -> None:
    render_brand_lockup(auth=True)
    st.markdown(ILLUSTRATION, unsafe_allow_html=True)

    if view == "signup":
        st.markdown(
            '<div class="auth-side-title">Already have an account?</div>'
            '<div class="auth-side-copy">Sign in to pick up where you left off.</div>',
            unsafe_allow_html=True,
        )
        st.button("Login", key="switch_to_login", on_click=_show_login, width="stretch")
    else:
        st.markdown(
            '<div class="auth-side-title">New to IncidentIQ?</div>'
            '<div class="auth-side-copy">Create an account to access your incident workspace.</div>',
            unsafe_allow_html=True,
        )
        st.button("Create Account", key="switch_to_signup", on_click=_show_signup, width="stretch")


def _render_signup_form() -> None:
    st.markdown(
        '<h1 class="auth-form-title">Create Account</h1>'
        '<p class="auth-form-subtitle">Create your account to manage incidents with confidence.</p>',
        unsafe_allow_html=True,
    )
    with st.form("signup_form"):
        full_name = st.text_input("Full Name", placeholder="Your full name")
        email = st.text_input("Email Address", placeholder="you@company.com")
        phone = st.text_input("Phone Number", placeholder="+1 (555) 000-0000")
        password = st.text_input("Password", type="password", placeholder="At least 8 characters")
        terms_accepted = st.checkbox("I agree to the Terms and Conditions")
        submitted = st.form_submit_button("Register", type="primary", width="stretch")

    st.caption("Demo accounts last for this Streamlit session only.")
    if not submitted:
        return
    if not full_name.strip():
        st.error("Please enter your full name.")
    elif not EMAIL_PATTERN.fullmatch(email.strip()):
        st.error("Please enter a valid email address.")
    elif not PHONE_PATTERN.fullmatch(phone.strip()) or sum(character.isdigit() for character in phone) < 7:
        st.error("Please enter a valid phone number.")
    elif len(password) < 8:
        st.error("Password must be at least 8 characters.")
    elif not terms_accepted:
        st.error("Please accept the Terms and Conditions to continue.")
    else:
        registered = register_user(
            st.session_state["demo_accounts"],
            full_name=full_name.strip(),
            email=email.strip(),
            phone=phone.strip(),
            password=password,
        )
        if registered:
            st.session_state["auth_view"] = "login"
            st.session_state["signup_success_notice"] = True
            st.rerun()
        else:
            st.error("An account with this email already exists. Please log in.")


def _render_login_form() -> None:
    st.markdown(
        '<h1 class="auth-form-title">Welcome back</h1>'
        '<p class="auth-form-subtitle">Sign in to continue to your operations workspace.</p>',
        unsafe_allow_html=True,
    )
    with st.form("login_form"):
        email = st.text_input("Email Address", placeholder="you@company.com", key="login_identity")
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            key="login_password",
        )
        submitted = st.form_submit_button("Login", type="primary", width="stretch")

    if submitted:
        if not EMAIL_PATTERN.fullmatch(email.strip()):
            st.error("Please enter a valid email address.")
        elif not password:
            st.error("Please enter your password.")
        elif authenticate_user(email, password, st.session_state["demo_accounts"]):
            st.session_state["is_authenticated"] = True
            st.session_state["auth_username"] = email.strip()
            st.session_state["login_success_notice"] = True
            st.session_state["navigation"] = "Dashboard"
            st.rerun()
        else:
            st.error("Invalid username or password")

    forgot_left, forgot_right = st.columns([1, 1])
    with forgot_right:
        if st.button("Forgot password?", type="tertiary", key="forgot_password"):
            st.session_state["auth_view"] = "reset"
            st.rerun()

    if st.session_state.pop("signup_success_notice", False):
        st.success("Account created successfully. Please sign in.")

    st.markdown(
        f"""
        <div class="demo-hint">
            <strong>Demo login</strong><br>
            Email: <code>{DEMO_USERNAME}</code><br>
            Password: <code>{DEMO_PASSWORD}</code>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_password_reset() -> None:
    st.markdown(
        '<h1 class="auth-form-title">Forgot your password?</h1>'
        '<p class="auth-form-subtitle">Enter your account email to request a password reset.</p>',
        unsafe_allow_html=True,
    )
    with st.form("password_reset_form"):
        email = st.text_input("Email Address", placeholder="you@company.com", key="password_reset_email")
        submitted = st.form_submit_button("Send reset link", type="primary", width="stretch")

    if submitted:
        if not EMAIL_PATTERN.fullmatch(email.strip()):
            st.error("Please enter a valid email address.")
        else:
            try:
                request_password_reset(email.strip())
            except PasswordResetNotConfiguredError as error:
                st.warning(
                    f"{error} Connect the reset flow in components/auth_adapter.py to enable this feature."
                )

    if st.button("Back to Login", key="back_to_login", type="tertiary"):
        _show_login()


def render_login() -> None:
    view = st.session_state.get("auth_view", "signup")
    st.markdown('<div class="auth-page-eyebrow">SECURE ACCESS</div>', unsafe_allow_html=True)

    with st.container(border=True, key="auth-shell"):
        left, right = st.columns([0.92, 1.08], gap="large")
        with left:
            with st.container(key="auth-side-panel"):
                _render_left_panel(view)
        with right:
            with st.container(key="auth-form-panel"):
                if view == "signup":
                    _render_signup_form()
                elif view == "reset":
                    _render_password_reset()
                else:
                    _render_login_form()
