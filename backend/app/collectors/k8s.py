"""Read-only Kubernetes evidence collectors."""

from kubernetes import client, config

from app.core.config import settings

PROJECT_CONTEXT = settings.project_context


def get_core_api():
    """Load Kubernetes configuration and create a CoreV1Api client."""
    config.load_kube_config(context=PROJECT_CONTEXT)
    return client.CoreV1Api()


def collect_pod_evidence():
    """Collect read-only evidence about Kubernetes Pods across all namespaces."""

    core_api = get_core_api()
    pod_list = core_api.list_pod_for_all_namespaces()

    return [
        build_pod_evidence(pod)
        for pod in pod_list.items
    ]
def build_pod_evidence(pod):
    """Convert a Kubernetes Pod into structured evidence."""

    container_statuses = (
        (pod.status.container_statuses or [])
        + (pod.status.init_container_statuses or [])
    )

    containers = []

    for container in container_statuses:
        state = container.state

        if state.waiting:
            state_name = "waiting"
            reason = state.waiting.reason
            message = state.waiting.message

        elif state.running:
            state_name = "running"
            reason = None
            message = None

        elif state.terminated:
            state_name = "terminated"
            reason = state.terminated.reason
            message = state.terminated.message

        else:
            state_name = "unknown"
            reason = None
            message = None

        containers.append({
            "container_name": container.name,
            "ready": container.ready,
            "restart_count": container.restart_count,
            "state": state_name,
            "reason": reason,
            "message": message,
        })

    return {
        "namespace": pod.metadata.namespace,
        "pod_name": pod.metadata.name,
        "phase": pod.status.phase,
        "ready": (
            bool(container_statuses)
            and all(container.ready for container in container_statuses)
        ),
        "restart_count": sum(
            container.restart_count for container in container_statuses
        ),
        "containers": containers,
    }


def collect_node_evidence():
    """Collect read-only evidence about Kubernetes Nodes."""
    core_api = get_core_api()
    node_list = core_api.list_node()

    evidence = []
    for node in node_list.items:
        conditions = {}
        for condition in node.status.conditions or []:
            conditions[condition.type] = condition.status

        evidence.append(
            {
                "node_name": node.metadata.name,
                "ready": conditions.get("Ready") == "True",
                "memory_pressure": conditions.get("MemoryPressure") == "True",
                "disk_pressure": conditions.get("DiskPressure") == "True",
                "pid_pressure": conditions.get("PIDPressure") == "True",
                "architecture": node.status.node_info.architecture,
                "operating_system": node.status.node_info.os_image,
                "container_runtime": node.status.node_info.container_runtime_version,
            }
        )
    return evidence


def collect_event_evidence():
    """Collect read-only Kubernetes Event evidence across all namespaces."""
    core_api = get_core_api()
    event_list = core_api.list_event_for_all_namespaces()

    evidence = []
    for event in event_list.items:
        evidence.append(
            {
                "namespace": event.metadata.namespace,
                "reason": event.reason,
                "event_type": event.type,
                "object_kind": event.involved_object.kind,
                "object_name": event.involved_object.name,
                "message": event.message,
                "count": event.count,
            }
        )
    return evidence


def collect_cluster_evidence():
    """Collect a complete read-only Kubernetes cluster snapshot."""
    return {
        "pods": collect_pod_evidence(),
        "nodes": collect_node_evidence(),
        "events": collect_event_evidence(),
    }


def collect_online_boutique_evidence():
    """Collect read-only evidence from Online Boutique Pods."""

    core_api = get_core_api()

    pod_list = core_api.list_namespaced_pod(
        namespace="default",
        label_selector="app",
    )

    return [
        build_pod_evidence(pod)
        for pod in pod_list.items
    ]
