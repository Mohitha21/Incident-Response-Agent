from base64 import b64encode
from pathlib import Path

import streamlit as st


LOGO_PATH = Path(__file__).resolve().parents[1] / "assets" / "incidentiq-mark.svg"
LOGO_DATA_URI = (
    "data:image/svg+xml;base64,"
    + b64encode(LOGO_PATH.read_bytes()).decode("ascii")
)


def logo_image(class_name: str = "brand-icon") -> str:
    return (
        f'<img class="{class_name}" src="{LOGO_DATA_URI}" '
        'alt="" aria-hidden="true">'
    )


def render_brand_lockup(*, auth: bool = False) -> None:
    if auth:
        container_class = "auth-brand"
        mark_class = "auth-brand-mark"
        name_class = "auth-brand-name"
        caption_class = "auth-brand-caption"
    else:
        container_class = "brand-lockup"
        mark_class = "brand-mark"
        name_class = "brand-name"
        caption_class = "brand-caption"

    st.markdown(
        f"""
        <div class="{container_class}">
            <div class="{mark_class}">{logo_image()}</div>
            <div>
                <div class="{name_class}">IncidentIQ</div>
                <div class="{caption_class}">IT OPERATIONS CENTER</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
