
from kubernetes import client, config

# Always use our project cluster explicitly.
PROJECT_CONTEXT = "kind-incident-response"


def get_core_api():
    """
    Load Kubernetes configuration and create
    a Core API client.
    """
    config.load_kube_config(context=PROJECT_CONTEXT)

    return client.CoreV1Api()


def collect_pod_evidence():
    """
    Collect read-only evidence about Kubernetes Pods.
    """

    core_api = get_core_api()

    pod_list = core_api.list_pod_for_all_namespaces()

    evidence = []

    for pod in pod_list.items:

        container_statuses = pod.status.container_statuses or []

        all_containers_ready = (
            bool(container_statuses)
            and all(status.ready for status in container_statuses)
        )

        total_restarts = sum(
            status.restart_count
            for status in container_statuses
        )

        pod_evidence = {
            "namespace": pod.metadata.namespace,
            "pod_name": pod.metadata.name,
            "phase": pod.status.phase,
            "ready": all_containers_ready,
            "restart_count": total_restarts,
        }

        evidence.append(pod_evidence)

    return evidence

def collect_node_evidence():
    """
    Collect read-only evidence about Kubernetes Nodes.
    """

    core_api = get_core_api()

    node_list = core_api.list_node()

    evidence = []

    for node in node_list.items:

        conditions = {}

        for condition in node.status.conditions or []:
            conditions[condition.type] = condition.status

        node_evidence = {
            "node_name": node.metadata.name,
            "ready": conditions.get("Ready") == "True",
            "memory_pressure": conditions.get("MemoryPressure") == "True",
            "disk_pressure": conditions.get("DiskPressure") == "True",
            "pid_pressure": conditions.get("PIDPressure") == "True",
            "architecture": node.status.node_info.architecture,
            "operating_system": node.status.node_info.os_image,
            "container_runtime": node.status.node_info.container_runtime_version,
        }

        evidence.append(node_evidence)

    return evidence
def collect_event_evidence():
    """
    Collect read-only Kubernetes Event evidence.
    """

    core_api = get_core_api()

    event_list = core_api.list_event_for_all_namespaces()

    evidence = []

    for event in event_list.items:

        event_evidence = {
            "namespace": event.metadata.namespace,
            "reason": event.reason,
            "event_type": event.type,
            "object_kind": event.involved_object.kind,
            "object_name": event.involved_object.name,
            "message": event.message,
            "count": event.count,
        }

        evidence.append(event_evidence)

    return evidence
def collect_cluster_evidence():
    """
    Collect a complete read-only Kubernetes cluster snapshot.
    """

    return {
        "pods": collect_pod_evidence(),
        "nodes": collect_node_evidence(),
        "events": collect_event_evidence(),
    }
def collect_online_boutique_evidence():
    """
    Collect read-only evidence from Online Boutique Pods.
    """

    core_api = get_core_api()

    pod_list = core_api.list_namespaced_pod(
        namespace="default",
        label_selector="app"
    )

    evidence = []

    for pod in pod_list.items:

        container_statuses = pod.status.container_statuses or []

        all_containers_ready = (
            bool(container_statuses)
            and all(status.ready for status in container_statuses)
        )

        total_restarts = sum(
            status.restart_count
            for status in container_statuses
        )

        pod_evidence = {
            "namespace": pod.metadata.namespace,
            "pod_name": pod.metadata.name,
            "phase": pod.status.phase,
            "ready": all_containers_ready,
            "restart_count": total_restarts,
        }

        evidence.append(pod_evidence)

    return evidence
