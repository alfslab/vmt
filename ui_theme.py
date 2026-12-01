"""PatternFly 6 inspired presentation layer for the Streamlit application."""

from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st


_BRAND_LOGO_SVG = (
    Path(__file__).resolve().parent / "assets" / "virtual-migration-toolkit.svg"
).read_text(encoding="utf-8")


PATTERNFLY_CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@500;600;700&family=Red+Hat+Mono:wght@400;500&family=Red+Hat+Text:wght@400;500;600&display=swap');

:root {
    --pf6-color-bg-page: #f2f2f2;
    --pf6-color-bg-surface: #ffffff;
    --pf6-color-bg-subtle: #f5f5f5;
    --pf6-color-bg-dark: #151515;
    --pf6-color-bg-dark-hover: #3c3f42;
    --pf6-color-text: #151515;
    --pf6-color-text-muted: #4f5255;
    --pf6-color-border: #d2d2d2;
    --pf6-color-border-strong: #8a8d90;
    --pf6-color-primary: #0066cc;
    --pf6-color-primary-hover: #004080;
    --pf6-color-brand: #ee0000;
    --pf6-color-success: #3e8635;
    --pf6-color-warning: #f0ab00;
    --pf6-color-danger: #c9190b;
    --pf6-focus: #73bcf7;
    --pf6-radius: 3px;
}

html, body, [class*="css"] {
    font-family: "Red Hat Text", Arial, sans-serif;
    color: var(--pf6-color-text);
}

header[data-testid="stHeader"] {
    height: 0;
    min-height: 0;
    background: transparent;
}

[data-testid="stToolbar"], [data-testid="stDecoration"] {
    display: none !important;
}

[data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: var(--pf6-color-bg-page);
}

.stMainBlockContainer {
    max-width: none;
    padding: 1rem 1.5rem 2rem;
}

.stMarkdown, [data-testid="stMarkdown"], p, li {
    font-family: "Red Hat Text", Arial, sans-serif;
    color: var(--pf6-color-text);
    font-size: 0.875rem;
    line-height: 1.5;
}

h1, h2, h3, h4, h5, h6 {
    font-family: "Red Hat Display", Arial, sans-serif !important;
    color: var(--pf6-color-text) !important;
    font-weight: 700 !important;
    line-height: 1.3 !important;
    letter-spacing: 0 !important;
}

h1 { font-size: 1.5rem !important; margin: 0 0 0.5rem !important; }
h2 { font-size: 1.25rem !important; margin: 1.25rem 0 0.5rem !important; }
h3 { font-size: 1.125rem !important; margin: 1rem 0 0.4rem !important; }

a { color: var(--pf6-color-primary) !important; font-weight: 500; }
a:hover { color: var(--pf6-color-primary-hover) !important; }

.pf6-masthead {
    min-height: 4rem;
    margin: -1rem -1.5rem 1rem;
    padding: 0 1.5rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    color: #ffffff;
    background: var(--pf6-color-bg-dark);
    border-bottom: 3px solid var(--pf6-color-brand);
}

.pf6-masthead__brand {
    min-width: 0;
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

.pf6-masthead__mark {
    width: 2.5rem;
    height: 2.5rem;
    flex: 0 0 auto;
    display: grid;
    place-items: center;
}

.pf6-masthead__mark svg {
    width: 100%;
    height: 100%;
}

.pf6-masthead__mark svg rect[fill="#151515"] {
    fill: #ffffff;
}

.pf6-masthead__title {
    font-family: "Red Hat Display", Arial, sans-serif;
    font-size: 1.125rem;
    line-height: 1.2;
    font-weight: 700;
    color: #ffffff;
}

.pf6-masthead__subtitle {
    margin-top: 0.15rem;
    color: #c7c7c7;
    font-size: 0.75rem;
    line-height: 1.25;
}

.pf6-masthead__context {
    color: #f0f0f0;
    font-size: 0.75rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    white-space: nowrap;
}

[data-testid="stSidebar"] {
    background: var(--pf6-color-bg-dark) !important;
    border-right: 1px solid #4f5255;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 0.75rem;
}

[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebar"] button {
    color: #ffffff;
}

[data-testid="stSidebar"] hr {
    border-color: #4f5255;
    margin: 0.5rem 0;
}

[data-testid="stSidebar"] [role="radiogroup"] > label {
    min-height: 2.75rem;
    margin: 0 -1rem;
    padding: 0.75rem 1rem;
    display: flex;
    align-items: center;
    color: #f0f0f0 !important;
    border-left: 3px solid transparent;
    transition: background-color 120ms ease, border-color 120ms ease;
}

[data-testid="stSidebar"] [role="radiogroup"] > label:hover {
    background: var(--pf6-color-bg-dark-hover);
}

[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) {
    background: var(--pf6-color-bg-dark-hover);
    border-left-color: var(--pf6-focus);
    font-weight: 600;
}

[data-testid="stSidebar"] [role="radiogroup"] input {
    position: absolute;
    opacity: 0;
    pointer-events: none;
}

[data-testid="stSidebar"] [role="radiogroup"] p,
[data-testid="stSidebar"] [role="radiogroup"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown {
    color: #f0f0f0 !important;
    font-size: 0.875rem !important;
}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #c7c7c7 !important;
    font-size: 0.75rem !important;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

.st-key-pf6_primary_nav {
    margin: 0 -1.5rem 1.25rem;
    padding: 0 1.5rem;
    overflow-x: auto;
    border-bottom: 1px solid var(--pf6-color-border);
    background: var(--pf6-color-bg-surface);
}

.st-key-pf6_primary_nav [data-testid="stRadio"] {
    margin-bottom: 0;
}

.st-key-pf6_primary_nav [role="radiogroup"] {
    display: flex;
    flex-wrap: nowrap;
    gap: 1.5rem;
    width: max-content;
    min-width: 100%;
}

.st-key-pf6_primary_nav [role="radiogroup"] > label {
    min-height: 3rem;
    margin: 0;
    padding: 0.8rem 0 0.65rem;
    color: var(--pf6-color-text-muted) !important;
    border-bottom: 3px solid transparent;
    white-space: nowrap;
}

.st-key-pf6_primary_nav [data-testid="stRadioOption"] > div > div:first-child,
.st-key-pf6_primary_nav [role="radiogroup"] > label > div > div:first-child {
    display: none !important;
}

.st-key-pf6_primary_nav [data-testid="stRadioOption"] p {
    color: inherit !important;
    font-size: 0.875rem !important;
}

.st-key-pf6_primary_nav [role="radiogroup"] > label:hover {
    color: var(--pf6-color-primary) !important;
}

.st-key-pf6_primary_nav [role="radiogroup"] > label:has(input:checked),
.st-key-pf6_primary_nav [data-testid="stRadioOption"][data-selected="true"] {
    color: var(--pf6-color-primary) !important;
    border-bottom-color: var(--pf6-color-primary);
    font-weight: 600;
}

.st-key-pf6_primary_nav [role="radiogroup"] > label:has(input:focus-visible) {
    outline: 2px solid var(--pf6-focus);
    outline-offset: -2px;
}

.st-key-pf6_primary_nav [role="radiogroup"] input {
    position: absolute;
    opacity: 0;
    pointer-events: none;
}

.st-key-pf6_primary_nav [data-testid="stWidgetLabel"] {
    display: none;
}

.stButton > button, .stDownloadButton > button, [data-testid="stPopover"] > button {
    min-height: 2.25rem;
    padding: 0.375rem 1rem;
    border-radius: var(--pf6-radius) !important;
    border: 1px solid var(--pf6-color-primary);
    background: var(--pf6-color-bg-surface);
    color: var(--pf6-color-primary);
    font-family: "Red Hat Text", Arial, sans-serif;
    font-size: 0.875rem;
    font-weight: 600;
    box-shadow: none !important;
}

.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
[data-testid="stBaseButton-primary"] {
    background: var(--pf6-color-primary) !important;
    border-color: var(--pf6-color-primary) !important;
    color: #ffffff !important;
}

.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stPopover"] > button:hover {
    background: #e7f1fa;
    border-color: var(--pf6-color-primary-hover);
    color: var(--pf6-color-primary-hover);
}

.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover {
    background: var(--pf6-color-primary-hover) !important;
}

[data-testid="stBaseButton-primary"] p,
[data-testid="stBaseButton-primary"] span {
    color: #ffffff !important;
}

.stTextInput input, .stNumberInput input, .stTextArea textarea,
[data-baseweb="select"] > div, [data-baseweb="base-input"] {
    border-radius: var(--pf6-radius) !important;
    border-color: var(--pf6-color-border-strong) !important;
    background: var(--pf6-color-bg-surface) !important;
    color: var(--pf6-color-text) !important;
    font-family: "Red Hat Text", Arial, sans-serif !important;
    font-size: 0.875rem !important;
    box-shadow: none !important;
}

.stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus,
[data-baseweb="select"] > div:focus-within {
    border-color: var(--pf6-color-primary) !important;
    box-shadow: 0 0 0 1px var(--pf6-color-primary) !important;
}

.stTextInput label, .stNumberInput label, .stTextArea label,
.stSelectbox label, .stCheckbox label, .stRadio > label,
[data-testid="stFileUploader"] label {
    color: var(--pf6-color-text) !important;
    font-size: 0.875rem !important;
    font-weight: 600 !important;
}

[data-testid="stFileUploader"] {
    padding: 1rem;
    border: 1px solid var(--pf6-color-border);
    border-radius: var(--pf6-radius);
    background: var(--pf6-color-bg-surface);
}

[data-testid="stFileUploaderDropzone"] {
    border: 1px dashed var(--pf6-color-border-strong) !important;
    border-radius: var(--pf6-radius) !important;
    background: var(--pf6-color-bg-subtle) !important;
}

[data-testid="stAlert"] {
    border: 1px solid var(--pf6-color-border);
    border-left: 4px solid var(--pf6-color-primary);
    border-radius: var(--pf6-radius);
    background: var(--pf6-color-bg-surface);
    box-shadow: none;
}

[data-testid="stMetric"] {
    min-height: 6rem;
    padding: 1rem;
    border: 1px solid var(--pf6-color-border);
    border-radius: var(--pf6-radius);
    background: var(--pf6-color-bg-surface);
}

[data-testid="stMetricValue"] {
    color: var(--pf6-color-text) !important;
    font-family: "Red Hat Display", Arial, sans-serif !important;
    font-size: 1.5rem !important;
    font-weight: 700 !important;
    font-variant-numeric: tabular-nums;
}

[data-testid="stMetricLabel"] {
    color: var(--pf6-color-text-muted) !important;
    font-size: 0.75rem !important;
    font-weight: 500 !important;
}

[data-testid="stDataFrame"], [data-testid="stTable"] {
    overflow: hidden;
    border: 1px solid var(--pf6-color-border);
    border-radius: var(--pf6-radius);
    background: var(--pf6-color-bg-surface);
}

[data-testid="stExpander"] {
    border: 1px solid var(--pf6-color-border) !important;
    border-radius: var(--pf6-radius) !important;
    background: var(--pf6-color-bg-surface);
}

.stTabs [data-baseweb="tab-list"] {
    gap: 1.5rem;
    border-bottom: 1px solid var(--pf6-color-border);
}

.stTabs [data-baseweb="tab"] {
    padding: 0.75rem 0;
    color: var(--pf6-color-text-muted);
    font-family: "Red Hat Text", Arial, sans-serif;
    font-size: 0.875rem;
    font-weight: 500;
}

.stTabs [aria-selected="true"] {
    color: var(--pf6-color-primary) !important;
    border-bottom: 3px solid var(--pf6-color-primary) !important;
}

[data-testid="stForm"] {
    border: 1px solid var(--pf6-color-border) !important;
    border-radius: var(--pf6-radius) !important;
    background: var(--pf6-color-bg-surface);
}

.vcenter-dialog-container, .deploy-cost-box, .splash-wrap {
    border: 1px solid var(--pf6-color-border) !important;
    border-radius: var(--pf6-radius) !important;
    background: var(--pf6-color-bg-surface) !important;
    box-shadow: none !important;
}

.vcenter-dialog-container { max-width: 32rem; margin: 0 auto; padding: 1.5rem; }
.vcenter-dialog-header { margin-bottom: 1rem; padding-bottom: 0.75rem; border-bottom: 1px solid var(--pf6-color-border); }
.vcenter-dialog-header i { color: var(--pf6-color-primary); margin-right: 0.5rem; }

.deploy-cost-box { padding: 1rem 1.5rem; margin: 0.75rem 0; }
.deploy-cost-box .cost-value {
    color: var(--pf6-color-text) !important;
    font-family: "Red Hat Display", Arial, sans-serif;
    font-size: 1.5rem !important;
    font-weight: 700 !important;
    font-variant-numeric: tabular-nums;
}
.deploy-cost-box .cost-label { color: var(--pf6-color-text-muted); font-size: 0.75rem; }
.deploy-cost-box .cost-total { margin-top: 0.5rem; color: var(--pf6-color-text) !important; font-weight: 600; }

.splash-wrap {
    max-width: 64rem;
    margin: 1rem auto 1.5rem;
    padding: 1.5rem 2rem 2rem;
    border-top: 4px solid var(--pf6-color-brand) !important;
}
.splash-head { margin-bottom: 1rem; text-align: left; }
.splash-head__identity {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}
.splash-head__logo {
    width: 3rem;
    height: 3rem;
    flex: 0 0 auto;
}
.splash-head__logo svg { width: 100%; height: 100%; }
.splash-head__identity h1 { margin: 0 !important; }
.splash-head p { color: var(--pf6-color-text-muted) !important; }

.pf6-auth-brand {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin: 0 0 1rem;
}
.pf6-auth-brand__logo {
    width: 3rem;
    height: 3rem;
    flex: 0 0 auto;
}
.pf6-auth-brand__logo svg { width: 100%; height: 100%; }
.pf6-auth-brand__title {
    font-family: "Red Hat Display", Arial, sans-serif;
    font-size: 1.5rem;
    font-weight: 700;
}

@media (max-width: 1199px) {
    .stMainBlockContainer { padding: 1rem 1rem 1.5rem; }
    .pf6-masthead { margin: -1rem -1rem 1rem; padding: 0 1rem; }
    .st-key-pf6_primary_nav { margin: 0 -1rem 1rem; padding: 0 1rem; }
}

@media (max-width: 767px) {
    .pf6-masthead { min-height: 3.5rem; }
    .pf6-masthead__context { display: none; }
    .pf6-masthead__title { font-size: 1rem; }
    .pf6-masthead__subtitle { display: none; }
    .splash-wrap { padding: 1rem; }
}
</style>
"""


def apply_patternfly_theme() -> None:
    """Apply PatternFly-aligned design tokens to Streamlit components."""
    st.markdown(
        "<link rel='stylesheet' "
        "href='https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css'>",
        unsafe_allow_html=True,
    )
    st.markdown(PATTERNFLY_CSS, unsafe_allow_html=True)


def brand_logo_svg(*, decorative: bool = True) -> str:
    """Return the scalable application brand mark for inline HTML use."""
    if decorative:
        return _BRAND_LOGO_SVG.replace(
            'role="img" aria-labelledby="vmt-logo-title"',
            'aria-hidden="true" focusable="false"',
        ).replace(
            '  <title id="vmt-logo-title">VirtualMigrationToolkit</title>\n', ""
        )
    return _BRAND_LOGO_SVG


def render_masthead(title: str, subtitle: str) -> None:
    """Render the persistent application identity area."""
    st.markdown(
        "<header class='pf6-masthead'>"
        "<div class='pf6-masthead__brand'>"
        f"<span class='pf6-masthead__mark'>{brand_logo_svg()}</span>"
        f"<div><div class='pf6-masthead__title'>{escape(title)}</div>"
        f"<div class='pf6-masthead__subtitle'>{escape(subtitle)}</div></div>"
        "</div>"
        "<div class='pf6-masthead__context'>OpenShift Virtualization</div>"
        "</header>",
        unsafe_allow_html=True,
    )
