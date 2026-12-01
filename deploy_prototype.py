# -*- coding: utf-8 -*-
"""
Generate install-config.yaml and run scripts for OpenShift prototype deployment
via openshift-install (AWS, Azure, IBM Cloud, Bare metal).
Credentials are not stored in install-config for AWS (use env vars); for Azure
we generate osServicePrincipal.json; for IBM Cloud we document API key usage.
"""

import json
import re
import shlex
from typing import Optional, Tuple


_CLUSTER_NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,52}[a-z0-9])?$")
_DNS_NAME_RE = re.compile(
    r"^(?=.{1,253}\.?$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
    r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.?$"
)


def _escape_pull_secret(secret: str) -> str:
    """Ensure pull secret is a single-line string suitable for YAML (single-quoted)."""
    s = secret.replace("\n", " ").replace("\r", " ").strip()
    return s.replace("'", "''")  # YAML single-quote escape


def build_install_config(
    platform: str,
    cluster_name: str,
    base_domain: str,
    pull_secret_content: str,
    ssh_public_key: Optional[str] = None,
    # AWS
    aws_region: Optional[str] = None,
    # Azure
    azure_region: Optional[str] = None,
    azure_base_domain_resource_group: Optional[str] = None,
    # IBM Cloud
    ibmcloud_region: Optional[str] = None,
    # Bare metal (on-prem)
    architecture: Optional[str] = None,
    # Cloud bare metal instance type (AWS/IBM/Azure)
    control_plane_type: Optional[str] = None,
    compute_type: Optional[str] = None,
) -> str:
    """
    Build install-config.yaml content as a string.
    platform: 'aws' | 'azure' | 'ibmcloud' | 'baremetal'
    pull_secret_content: raw JSON string from Red Hat pull secret.
    """
    if platform not in {"aws", "azure", "ibmcloud", "baremetal"}:
        raise ValueError("Unsupported platform")
    for validator, value in (
        (validate_cluster_name, cluster_name),
        (validate_base_domain, base_domain),
        (validate_pull_secret, pull_secret_content),
    ):
        valid, error = validator(value)
        if not valid:
            raise ValueError(error)

    def yaml_string(value: str) -> str:
        return json.dumps(value.strip())

    lines = [
        "apiVersion: v1",
        "baseDomain: " + yaml_string(base_domain),
        "metadata:",
        "  name: " + yaml_string(cluster_name),
        "pullSecret: '" + _escape_pull_secret(pull_secret_content) + "'",
    ]
    if ssh_public_key and ssh_public_key.strip():
        lines.append("sshKey: |")
        for k in ssh_public_key.strip().split("\n"):
            lines.append("  " + k)
    lines.append("platform:")
    if platform == "aws":
        region = aws_region or "us-east-1"
        lines.append("  aws:")
        lines.append("    region: " + yaml_string(region))
    elif platform == "azure":
        region = azure_region or "eastus"
        lines.append("  azure:")
        lines.append(
            "    baseDomainResourceGroupName: "
            + yaml_string(azure_base_domain_resource_group or "os4-common")
        )
        lines.append("    cloudName: AzurePublicCloud")
        lines.append("    region: " + yaml_string(region))
    elif platform == "ibmcloud":
        region = ibmcloud_region or "us-south"
        lines.append("  ibmcloud:")
        lines.append("    region: " + yaml_string(region))
    else:
        # baremetal / none
        lines.append("  none: {}")
    if platform == "baremetal" and architecture:
        lines.append("# Target architecture (use matching openshift-install binary): " + architecture)
    # Cloud bare metal: controlPlane and compute instance types
    instance_type = control_plane_type or compute_type
    if platform == "aws" and instance_type:
        lines.append("controlPlane:")
        lines.append("  platform:")
        lines.append("    aws:")
        lines.append("      type: " + yaml_string(instance_type))
        lines.append("compute:")
        lines.append("- name: worker")
        lines.append("  platform:")
        lines.append("    aws:")
        lines.append("      type: " + yaml_string(compute_type or instance_type))
        lines.append("  replicas: 3")
    elif platform == "ibmcloud" and instance_type:
        lines.append("controlPlane:")
        lines.append("  platform:")
        lines.append("    ibmcloud:")
        lines.append("      type: " + yaml_string(instance_type))
        lines.append("compute:")
        lines.append("- name: worker")
        lines.append("  platform:")
        lines.append("    ibmcloud:")
        lines.append("      type: " + yaml_string(compute_type or instance_type))
        lines.append("  replicas: 3")
    elif platform == "azure" and instance_type:
        lines.append("controlPlane:")
        lines.append("  platform:")
        lines.append("    azure:")
        lines.append("      type: " + yaml_string(instance_type))
        lines.append("compute:")
        lines.append("- name: worker")
        lines.append("  platform:")
        lines.append("    azure:")
        lines.append("      type: " + yaml_string(compute_type or instance_type))
        lines.append("  replicas: 3")
    lines.append("networking:")
    lines.append("  networkType: OVNKubernetes")
    lines.append("  machineNetwork:")
    lines.append("  - cidr: 10.0.0.0/16")
    return "\n".join(lines)


def build_azure_credentials_json(
    subscription_id: str,
    tenant_id: str,
    client_id: str,
    client_secret: str,
) -> str:
    """Build osServicePrincipal.json content for Azure (non-interactive install)."""
    return json.dumps({
        "subscriptionId": subscription_id.strip(),
        "tenantId": tenant_id.strip(),
        "clientId": client_id.strip(),
        "clientSecret": client_secret.strip(),
    }, indent=2)


def build_run_script(
    platform: str,
    cluster_name: str,
    install_dir: str = "./cluster",
    aws_region: Optional[str] = None,
    azure_credentials_path: Optional[str] = None,
    ibmcloud_region: Optional[str] = None,
) -> str:
    """
    Build a shell script that documents env vars and runs openshift-install.
    Credentials are NOT embedded; use placeholders so the script is safe to store.
    """
    lines = [
        "#!/usr/bin/env bash",
        "# OpenShift prototype cluster deployment (generated). Do not commit with real credentials.",
        "set -e",
        "",
        "INSTALL_DIR=" + shlex.quote(install_dir),
        "mkdir -p \"$INSTALL_DIR\"",
        "",
    ]
    if platform == "aws":
        lines.append("# Set AWS credentials (env vars) before running:")
        lines.append("export AWS_ACCESS_KEY_ID=\"<your-access-key-id>\"")
        lines.append("export AWS_SECRET_ACCESS_KEY=\"<your-secret-access-key>\"")
        lines.append("export AWS_REGION=" + shlex.quote(aws_region or "us-east-1"))
        lines.append("")
    elif platform == "azure":
        lines.append("# Azure: copy osServicePrincipal.json to ~/.azure/ or set AZURE_AUTH_LOCATION")
        lines.append("mkdir -p ~/.azure")
        if azure_credentials_path:
            lines.append("cp " + shlex.quote(azure_credentials_path) + " ~/.azure/osServicePrincipal.json")
        else:
            lines.append("# cp /path/to/osServicePrincipal.json ~/.azure/osServicePrincipal.json")
        lines.append("")
    elif platform == "ibmcloud":
        lines.append("# Set IBM Cloud API key (env var) before running:")
        lines.append("export IBMCLOUD_API_KEY=\"<your-ibmcloud-api-key>\"")
        if ibmcloud_region:
            lines.append("export IBMCLOUD_REGION=" + shlex.quote(ibmcloud_region))
        lines.append("")
    lines.append("# Copy install-config.yaml into $INSTALL_DIR, then run:")
    lines.append("openshift-install create cluster --dir=\"$INSTALL_DIR\" --log-level=info")
    lines.append("# Or create install-config only: openshift-install create install-config --dir=\"$INSTALL_DIR\"")
    return "\n".join(lines)


def build_destroy_script(install_dir: str = "./cluster", log_level: str = "info") -> str:
    """
    Build a shell script that runs openshift-install destroy cluster.
    Uses the same install directory that was used for create cluster (must contain metadata).
    """
    if log_level not in {"debug", "info", "warn", "error"}:
        raise ValueError("Unsupported log level")
    safe_dir = shlex.quote(install_dir)
    lines = [
        "#!/usr/bin/env bash",
        "# Destroy OpenShift cluster (openshift-install destroy cluster).",
        "# Ensure the install dir contains the metadata from the cluster you want to destroy.",
        "set -e",
        "",
        "INSTALL_DIR=" + safe_dir,
        "if [[ ! -d \"$INSTALL_DIR\" ]]; then",
        "  echo \"Error: Install directory $INSTALL_DIR not found.\" >&2",
        "  exit 1",
        "fi",
        "",
        "# Optional: set cloud credentials if destroy needs them (e.g. AWS_ACCESS_KEY_ID, etc.)",
        "echo \"Destroying cluster (install dir: $INSTALL_DIR)...\"",
        "openshift-install destroy cluster --dir=\"$INSTALL_DIR\" --log-level=" + log_level,
        "echo \"Done.\"",
    ]
    return "\n".join(lines)


def validate_cluster_name(name: str) -> Tuple[bool, str]:
    """Validate the OpenShift cluster name as a short DNS label."""
    if not name or not name.strip():
        return False, "Cluster name is required"
    s = name.strip()
    if not _CLUSTER_NAME_RE.fullmatch(s):
        return False, (
            "Use 1–54 lowercase letters, numbers or hyphens; "
            "the name must start and end with a letter or number"
        )
    return True, ""


def validate_base_domain(domain: str) -> Tuple[bool, str]:
    """Validate a fully qualified base domain used by openshift-install."""
    value = (domain or "").strip().lower()
    if not value:
        return False, "Base domain is required"
    if not _DNS_NAME_RE.fullmatch(value):
        return False, "Base domain must be a valid DNS name, for example example.com"
    return True, ""


def validate_pull_secret(content: str) -> Tuple[bool, str]:
    """Validate that the pull secret is JSON with a non-empty auths mapping."""
    if not content or not content.strip():
        return False, "Pull secret is required"
    try:
        parsed = json.loads(content)
    except (TypeError, json.JSONDecodeError):
        return False, "Pull secret must be valid JSON"
    if not isinstance(parsed, dict) or not isinstance(parsed.get("auths"), dict):
        return False, "Pull secret must contain an 'auths' object"
    if not parsed["auths"]:
        return False, "Pull secret 'auths' object must not be empty"
    return True, ""
