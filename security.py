"""Authentication helpers for the Streamlit application boundary."""

from __future__ import annotations

import hmac
import os

import streamlit as st

from ui_theme import brand_logo_svg


_TRUE_VALUES = {"1", "true", "yes", "on"}


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in _TRUE_VALUES


def require_access_token() -> None:
    """Stop rendering until the configured access token is supplied.

    Local development remains frictionless unless ``AMT_REQUIRE_AUTH`` is true.
    Cluster manifests set that flag and obtain ``AMT_ACCESS_TOKEN`` from a
    Kubernetes Secret, so deployed instances fail closed.
    """
    require_auth = _env_flag("AMT_REQUIRE_AUTH")
    expected_token = os.getenv("AMT_ACCESS_TOKEN", "").strip()

    if not require_auth and not expected_token:
        return

    if not expected_token:
        st.error(
            "Authentication is required, but AMT_ACCESS_TOKEN is not configured. "
            "Create the amt-access secret before starting the deployment."
        )
        st.stop()

    if st.session_state.get("amt_authenticated") is True:
        return

    st.markdown(
        "<div class='pf6-auth-brand'>"
        f"<span class='pf6-auth-brand__logo'>{brand_logo_svg()}</span>"
        "<span class='pf6-auth-brand__title'>VirtualMigrationToolkit</span>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.caption("Enter the deployment access token to continue.")
    with st.form("amt_auth_form", clear_on_submit=True):
        supplied_token = st.text_input("Access token", type="password")
        submitted = st.form_submit_button("Sign in", type="primary")

    if submitted:
        if hmac.compare_digest(supplied_token, expected_token):
            st.session_state["amt_authenticated"] = True
            st.rerun()
        else:
            st.error("Invalid access token.")
    st.stop()

