# -*- coding: utf-8 -*-
"""
OS analysis: list guest operating systems from VMs and assess supportability
from Microsoft and Red Hat perspectives.
"""

from functools import lru_cache
import logging
import re

import pandas as pd
import requests

logger = logging.getLogger(__name__)

# Microsoft Windows Server support (Extended Support End date)
# Source: https://learn.microsoft.com/lifecycle/products/
MS_SUPPORT = {
    "windows server 2025": ("supported", "2034", "Extended support"),
    "windows server 2022": ("supported", "2031", "Extended support"),
    "windows server 2019": ("supported", "2029", "Extended support"),
    "windows server 2016": ("supported", "2027", "Extended support"),
    "windows server 2012 r2": ("eol", "2023", "End of support"),
    "windows server 2012": ("eol", "2023", "End of support"),
    "windows server 2008 r2": ("eol", "2020", "End of support"),
    "windows server 2008": ("eol", "2020", "End of support"),
    "windows 11": ("supported", "2032", "Consumer support"),
    "windows 10": ("supported", "2025", "Consumer support"),
    "windows 8.1": ("eol", "2023", "End of support"),
    "windows 7": ("eol", "2020", "End of support"),
}

RH_LIFECYCLE_API = "https://access.redhat.com/product-life-cycles/api/v1/products"
RH_PRODUCT_NAME = "Red Hat Enterprise Linux"

# Used only when the official API is temporarily unavailable. Current versions
# mirror Red Hat Product Life Cycle data; legacy notes come from Red Hat's
# retired and extended-support policies.
RH_LIFECYCLE_FALLBACK = {
    "10": ("supported", "2030-05-31", "Full Support"),
    "9": ("supported", "2027-05-31", "Full Support"),
    "8": ("maintenance", "2029-05-31", "Maintenance Support"),
    "7": ("maintenance", "2029-05-31", "ELS add-on; eligible RHEL 7.9 subscriptions only"),
    "6": ("maintenance", "2030-12-31", "ELS Long-Life add-on; eligible RHEL 6.10 subscriptions only"),
    "5": ("eol", "2020-11-30", "Retired"),
}

RHEL_VERSION_RE = re.compile(
    r"(?:\brhel[\s_-]*|red\s*hat\s+enterprise\s+linux"
    r"(?:\s+(?:server|workstation|desktop))?(?:\s+release)?\s+)"
    r"(?P<major>\d+)(?:\.(?P<minor>\d+))?",
    re.IGNORECASE,
)


def _normalize_os(guest_os: str) -> str:
    """Normalize guest OS string for matching."""
    if not guest_os or (isinstance(guest_os, float) and pd.isna(guest_os)):
        return ""
    s = str(guest_os).strip().lower()
    return s


def _match_ms_support(guest_os: str) -> tuple[str, str, str]:
    """Match OS to Microsoft support. Returns (status, date, note)."""
    s = _normalize_os(guest_os)
    if not s:
        return ("unknown", "—", "")
    # Check longer patterns first for specificity
    for pattern, (status, date, note) in sorted(MS_SUPPORT.items(), key=lambda x: -len(x[0])):
        if pattern in s:
            return (status, date, note)
    if "windows" in s or "win" in s:
        return ("unknown", "—", "Version not in database")
    return ("other", "—", "Not a Microsoft product")


def _iso_date(value: object) -> str:
    """Return the YYYY-MM-DD portion of a Red Hat API date."""
    text = str(value or "")
    return text[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", text) else "—"


def _parse_rh_lifecycle(payload: dict) -> dict[str, tuple[str, str, str]]:
    """Convert Red Hat Product Life Cycle API data into matcher records."""
    products = payload.get("data", []) if isinstance(payload, dict) else []
    product = next(
        (item for item in products if item.get("name") == RH_PRODUCT_NAME),
        None,
    )
    if not product:
        raise ValueError("Red Hat Enterprise Linux lifecycle data missing")

    lifecycle: dict[str, tuple[str, str, str]] = {}
    for version in product.get("versions", []):
        major = str(version.get("name", "")).strip()
        phase_type = str(version.get("type", "")).strip()
        phase_key = phase_type.lower()
        phases = {
            str(phase.get("name", "")).lower(): phase
            for phase in version.get("phases", [])
        }

        if phase_key == "full support":
            status = "supported"
            end_phase = "full support"
        elif phase_key == "maintenance support":
            status = "maintenance"
            end_phase = "maintenance support"
        elif "extended life cycle support" in phase_key or "elcp" in phase_key:
            status = "maintenance"
            end_phase = "extended life cycle support (els) add-on"
        else:
            status = "eol"
            end_phase = "extended life phase"

        phase_end = _iso_date(phases.get(end_phase, {}).get("end_date"))
        note = f"{phase_type} (Red Hat Product Life Cycle API)"
        if major:
            lifecycle[major] = (status, phase_end, note)

    if not lifecycle:
        raise ValueError("No RHEL versions in lifecycle response")
    return lifecycle


@lru_cache(maxsize=1)
def _get_rh_lifecycle() -> dict[str, tuple[str, str, str]]:
    """Load current RHEL lifecycle data once per application process."""
    try:
        response = requests.get(
            RH_LIFECYCLE_API,
            params={"name": RH_PRODUCT_NAME},
            timeout=5,
        )
        response.raise_for_status()
        lifecycle = _parse_rh_lifecycle(response.json())
        return {**RH_LIFECYCLE_FALLBACK, **lifecycle}
    except (requests.RequestException, ValueError, TypeError) as exc:
        logger.warning("Using fallback RHEL lifecycle data: %s", exc)
        return RH_LIFECYCLE_FALLBACK.copy()


def _match_rh_support(guest_os: str) -> tuple[str, str, str]:
    """Match RHEL names and VMware guest IDs to official lifecycle data."""
    s = _normalize_os(guest_os)
    if not s:
        return ("unknown", "—", "")

    match = RHEL_VERSION_RE.search(s)
    if match:
        major = match.group("major")
        record = _get_rh_lifecycle().get(major)
        if record:
            return record
        return (
            "unknown",
            "—",
            f"RHEL {major} is not present in Red Hat Product Life Cycle data",
        )

    if "red hat enterprise linux" in s or re.search(r"\brhel\b", s):
        return ("unknown", "—", "RHEL version could not be detected")

    if any(name in s for name in ("centos", "rocky", "alma", "fedora")):
        return ("other", "—", "Not covered by the RHEL product lifecycle")

    return ("other", "—", "Not a Red Hat product")


def compute_os_analysis(vm_df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate VMs by guest OS and add Microsoft/Red Hat support columns.
    Returns DataFrame with: OS, VMs, vCPUs, Microsoft status, MS date, MS note, Red Hat status, RH date, RH note.
    """
    if vm_df.empty:
        return pd.DataFrame()

    # Resolve OS column - try standard name first, then common alternatives
    os_col = None
    for name in ("guest_os", "Guest OS", "OS", "GuestOS", "os", "Operating System"):
        if name in vm_df.columns:
            os_col = name
            break
    if not os_col:
        # Fallback: case-insensitive search for OS-related columns
        for col in vm_df.columns:
            c = str(col).lower()
            if c in ("guest_os", "guest os", "os", "guestos", "operating system"):
                os_col = col
                break
            if ("guest" in c or "operating" in c) and "os" in c:
                os_col = col
                break
    if not os_col:
        return pd.DataFrame()

    vm_df = vm_df.copy()
    vm_df["_os_norm"] = vm_df[os_col].fillna("").astype(str).str.strip()
    vm_df["_os_norm"] = vm_df["_os_norm"].replace("", "(unknown)")
    vm_df["_os_display"] = vm_df["_os_norm"]

    count_col = "vm" if "vm" in vm_df.columns else vm_df.columns[0]
    agg_dict = {count_col: "count"}
    if "cpus" in vm_df.columns:
        agg_dict["cpus"] = "sum"

    os_agg = vm_df.groupby("_os_display", dropna=False).agg(agg_dict).reset_index()
    rename_map = {count_col: "vms"}
    if "cpus" in agg_dict:
        rename_map["cpus"] = "vcpus"
    os_agg = os_agg.rename(columns=rename_map)
    if "vcpus" not in os_agg.columns:
        os_agg["vcpus"] = 0

    rows = []
    for _, row in os_agg.iterrows():
        os_name = row["_os_display"] if row["_os_display"] != "(unknown)" else ""
        ms_status, ms_date, ms_note = _match_ms_support(os_name)
        rh_status, rh_date, rh_note = _match_rh_support(os_name)
        rows.append({
            "os": os_name or "(unknown)",
            "vms": int(row["vms"]),
            "vcpus": int(row.get("vcpus", 0)),
            "ms_status": ms_status,
            "ms_date": ms_date,
            "ms_note": ms_note,
            "rh_status": rh_status,
            "rh_date": rh_date,
            "rh_note": rh_note,
        })

    return pd.DataFrame(rows)
