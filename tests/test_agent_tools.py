
from app.agent_tools import (
    analyze_metrics,
    analyze_pod_status,
    search_devops_knowledge,
)


def test_analyze_metrics():
    problem = (
        "CPU utilization at 95% and "
        "memory usage at 90%."
    )

    result = analyze_metrics(problem)

    assert result["cpu_percentage"] == 95
    assert result["memory_percentage"] == 90
    assert result["high_cpu_detected"] is True
    assert result["high_memory_detected"] is True


def test_analyze_pod_status():
    problem = (
        "Kubernetes pods are restarting "
        "with OOMKilled status."
    )

    result = analyze_pod_status(problem)

    assert result["issue_detected"] is True
    assert "OOMKilled" in result["detected_issues"]
    assert "Repeated pod restarts" in result["detected_issues"]


def test_image_pull_backoff_detection():
    problem = "Kubernetes pod has ImagePullBackOff error."

    result = analyze_pod_status(problem)

    assert "ImagePullBackOff" in result["detected_issues"]


def test_search_devops_knowledge():
    problem = "Application is returning HTTP 502 Bad Gateway."

    result = search_devops_knowledge(problem)

    assert result["documents_found"] > 0
    assert "HTTP 502 Bad Gateway" in result["knowledge"][0]
