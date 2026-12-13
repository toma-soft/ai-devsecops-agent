from kubernetes import client, config
from kubernetes.client.rest import ApiException


def load_kubernetes_config() -> None:
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()


def get_deployments_summary(namespace: str) -> list[dict]:
    load_kubernetes_config()

    apps_v1 = client.AppsV1Api()

    try:
        deployments = apps_v1.list_namespaced_deployment(namespace=namespace)
    except ApiException as exc:
        raise RuntimeError(
            f"Failed to list deployments in namespace '{namespace}': {exc}"
        ) from exc

    result = []

    for deployment in deployments.items:
        result.append(
            {
                "name": deployment.metadata.name,
                "replicas": deployment.spec.replicas or 0,
                "ready_replicas": deployment.status.ready_replicas or 0,
                "available_replicas": deployment.status.available_replicas or 0,
                "updated_replicas": deployment.status.updated_replicas or 0,
            }
        )

    return result


def format_deployments_summary(namespace: str, deployments: list[dict]) -> str:
    if not deployments:
        return f"No deployments found in namespace '{namespace}'."

    lines = [f"Kubernetes deployments in namespace '{namespace}':"]

    for item in deployments:
        lines.append(
            "- "
            f"name={item['name']}, "
            f"replicas={item['replicas']}, "
            f"ready_replicas={item['ready_replicas']}, "
            f"available_replicas={item['available_replicas']}, "
            f"updated_replicas={item['updated_replicas']}"
        )

    return "\n".join(lines)
