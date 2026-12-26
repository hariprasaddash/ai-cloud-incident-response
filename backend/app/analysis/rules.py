
"""Deterministic rules for Kubernetes incident detection."""

from typing import Any


RESTART_THRESHOLD = 5


def analyze_cluster_evidence(
    cluster_data: dict[str, Any],
) -> list[dict[str, Any]]:
    """Analyze Kubernetes evidence and return explainable findings."""

    findings = []

    # Rule 1: Detect CrashLoopBackOff.
    for pod in cluster_data.get("pods", []):
        for container in pod.get("containers", []):
            if container.get("reason") == "CrashLoopBackOff":
                findings.append({
                    "rule_id": "K8S-001",
                    "severity": "HIGH",
                    "resource_type": "Pod",
                    "resource_name": pod.get("pod_name"),
                    "namespace": pod.get("namespace"),
                    "title": "Container in CrashLoopBackOff",
                    "description": (
                        f"Container {container.get('container_name')} "
                        "is repeatedly failing to start."
                    ),
                    "evidence": {
                        "container": container.get("container_name"),
                        "reason": container.get("reason"),
                        "message": container.get("message"),
                        "restart_count": container.get("restart_count"),
                    },
                })

    # Rule 2: Detect Pods that are not ready.
    for pod in cluster_data.get("pods", []):
        if pod.get("ready") is False:
            findings.append({
                "rule_id": "K8S-002",
                "severity": "MEDIUM",
                "resource_type": "Pod",
                "resource_name": pod.get("pod_name"),
                "namespace": pod.get("namespace"),
                "title": "Pod is not ready",
                "description": (
                    "The Pod has one or more containers that are not ready."
                ),
                "evidence": {
                    "phase": pod.get("phase"),
                    "ready": pod.get("ready"),
                    "containers": pod.get("containers", []),
                },
            })


    # Rule 3: Detect high restarts in unhealthy Pods.
    for pod in cluster_data.get("pods", []):
        if pod.get("ready") is not False:
            continue

        for container in pod.get("containers", []):
            restart_count = container.get("restart_count", 0)

            if restart_count >= RESTART_THRESHOLD:
                findings.append({
                    "rule_id": "K8S-003",
                    "severity": "HIGH",
                    "resource_type": "Pod",
                    "resource_name": pod.get("pod_name"),
                    "namespace": pod.get("namespace"),
                    "title": "High restarts in unhealthy Pod",
                    "description": (
                        f"Container {container.get('container_name')} "
                        f"has restarted {restart_count} times, "
                        "and its Pod is not ready."
                    ),
                    "evidence": {
                        "container": container.get("container_name"),
                        "restart_count": restart_count,
                        "threshold": RESTART_THRESHOLD,
                        "pod_ready": pod.get("ready"),
                    },
                })


    # Rule 4: Detect unhealthy Kubernetes Nodes.
    for node in cluster_data.get("nodes", []):
        if node.get("ready") is False:
            findings.append({
                "rule_id": "K8S-004",
                "severity": "CRITICAL",
                "resource_type": "Node",
                "resource_name": node.get("node_name"),
                "namespace": None,
                "title": "Kubernetes node is not ready",
                "description": "The Kubernetes Node is reporting NotReady.",
                "evidence": {
                    "ready": node.get("ready"),
                },
            })

    # Rule 5: Detect node resource pressure.
    for node in cluster_data.get("nodes", []):
        for condition in (
            "memory_pressure",
            "disk_pressure",
            "pid_pressure",
        ):
            if node.get(condition) is True:
                findings.append({
                    "rule_id": "K8S-005",
                    "severity": "HIGH",
                    "resource_type": "Node",
                    "resource_name": node.get("node_name"),
                    "namespace": None,
                    "title": f"Node {condition.replace('_', ' ')}",
                    "description": (
                        f"The node reports {condition.replace('_', ' ')}."
                    ),
                    "evidence": {
                        condition: True,
                    },
                })

    return findings
