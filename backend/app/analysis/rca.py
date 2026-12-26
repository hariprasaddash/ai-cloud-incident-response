"""Deterministic root cause analysis for Kubernetes incidents."""

from collections import defaultdict
from typing import Any


def correlate_findings(
    findings: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Group findings by affected Kubernetes resource."""

    grouped = defaultdict(list)

    for finding in findings:
        resource_key = (
            finding.get("resource_type"),
            finding.get("resource_name"),
            finding.get("namespace"),
        )

        grouped[resource_key].append(finding)

    correlated = []

    for (resource_type, resource_name, namespace), group in grouped.items():
        correlated.append({
            "resource_type": resource_type,
            "resource_name": resource_name,
            "namespace": namespace,
            "findings": group,
            "rule_ids": sorted({
                finding.get("rule_id")
                for finding in group
            }),
        })

    return correlated


def identify_probable_cause(
    group: dict[str, Any],
) -> dict[str, Any]:
    """Identify a probable cause from correlated findings."""

    rule_ids = set(group["rule_ids"])

    if "K8S-001" in rule_ids:
        cause = "Container startup failure or repeated startup crash"

        recommendations = [
            "Inspect the container logs.",
            "Review container startup configuration.",
            "Check recent deployment and image changes.",
        ]

        evidence = [
            "CrashLoopBackOff detected in container state."
        ]

        for finding in group["findings"]:
            if finding.get("rule_id") == "K8S-001":
                details = finding.get("evidence", {})

                evidence.append(
                    f"Container: {details.get('container')}"
                )
                evidence.append(
                    f"Restart count: {details.get('restart_count')}"
                )

            elif finding.get("rule_id") == "K8S-002":
                evidence.append("Pod readiness is false.")

        return {
            "probable_cause": cause,
            "supporting_evidence": evidence,
            "recommendations": recommendations,
            "confidence_status": "not_calibrated",
            "confidence_score": None,
            "confirmed": False,
        }

    return {
        "probable_cause": "Insufficient evidence to identify a probable cause.",
        "supporting_evidence": [],
        "recommendations": [
            "Collect additional Kubernetes events and container logs."
        ],
        "confidence_status": "insufficient_evidence",
        "confidence_score": None,
        "confirmed": False,
    }


def perform_root_cause_analysis(
    findings: list[dict[str, Any]],
) -> dict[str, Any]:
    """Correlate findings and produce structured RCA results."""

    correlated_groups = correlate_findings(findings)

    root_causes = [
        {
            "resource": {
                "resource_type": group["resource_type"],
                "resource_name": group["resource_name"],
                "namespace": group["namespace"],
            },
            **identify_probable_cause(group),
        }
        for group in correlated_groups
    ]

    return {
        "root_causes": root_causes,
        "root_cause_count": len(root_causes),
        "analysis_type": "deterministic",
    }
