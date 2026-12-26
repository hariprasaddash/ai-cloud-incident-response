"""Service for analyzing stored Kubernetes incident evidence."""

from sqlalchemy.orm import Session

from app.analysis.rules import analyze_cluster_evidence
from app.analysis.rca import perform_root_cause_analysis
from app.models.evidence import IncidentEvidence

SEVERITY_PRIORITY = {
    "UNKNOWN": 0,
    "LOW": 1,
    "MEDIUM": 2,
    "HIGH": 3,
    "CRITICAL": 4,
}


def calculate_incident_severity(findings: list[dict]) -> str:
    """Calculate incident severity from detected findings."""

    if not findings:
        return "UNKNOWN"

    return max(
        (
            finding.get("severity", "UNKNOWN").upper()
            for finding in findings
        ),
        key=lambda severity: SEVERITY_PRIORITY.get(severity, 0),
    )


def aggregate_findings(findings: list[dict]) -> dict:
    """Summarize findings by severity and affected resource."""

    severity_counts = {
        severity: 0
        for severity in SEVERITY_PRIORITY
    }

    affected_resources = set()

    for finding in findings:
        severity = finding.get("severity", "UNKNOWN").upper()

        if severity in severity_counts:
            severity_counts[severity] += 1

        resource_type = finding.get("resource_type", "Unknown")
        resource_name = finding.get("resource_name", "Unknown")
        namespace = finding.get("namespace") or "cluster"

        affected_resources.add(
            f"{resource_type}/{resource_name} ({namespace})"
        )

    return {
        "severity_counts": severity_counts,
        "affected_resources": sorted(affected_resources),
        "affected_resource_count": len(affected_resources),
    }


def analyze_incident_evidence(
    db: Session,
    incident_id,
) -> dict:
    """Load stored evidence and execute deterministic analysis rules."""

    evidence_records = (
        db.query(IncidentEvidence)
        .filter(IncidentEvidence.incident_id == incident_id)
        .order_by(IncidentEvidence.collected_at.desc())
        .all()
    )

    cluster_data = {
        "pods": [],
        "nodes": [],
        "events": [],
    }

    for record in evidence_records:
        if record.evidence_type == "POD":
            cluster_data["pods"].append(record.data)

        elif record.evidence_type == "NODE":
            cluster_data["nodes"].append(record.data)

        elif record.evidence_type == "EVENT":
            cluster_data["events"].append(record.data)

    if not evidence_records:
        return {
            "evidence_count": 0,
            "findings_count": 0,
            "calculated_severity": "UNKNOWN",
            "aggregation": aggregate_findings([]),
            "findings": [],
            "rca": perform_root_cause_analysis([]),
            "message": "No stored evidence available for analysis.",
        }

    findings = analyze_cluster_evidence(cluster_data)

    rca_result = perform_root_cause_analysis(findings)

    return {
        "evidence_count": len(evidence_records),
        "findings_count": len(findings),
        "calculated_severity": calculate_incident_severity(findings),
        "aggregation": aggregate_findings(findings),
        "findings": findings,
        "rca": rca_result,
        "message": "Incident evidence analysis completed.",
    }
