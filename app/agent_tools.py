
import re

from app.retrieval import retrieve_knowledge


def analyze_metrics(problem: str):
    """Identify CPU and memory symptoms from incident text."""

    text = problem.lower()

    cpu_match = re.search(r"cpu(?:\s+utilization)?\s*(?:at|of|:)?\s*(\d+)%", text)
    memory_match = re.search(
        r"memory(?:\s+usage)?\s*(?:at|of|:)?\s*(\d+)%",
        text
    )

    return {
        "source": "incident_description",
        "cpu_percentage": (
            int(cpu_match.group(1)) if cpu_match else None
        ),
        "memory_percentage": (
            int(memory_match.group(1)) if memory_match else None
        ),
        "high_cpu_detected": (
            bool(cpu_match) and int(cpu_match.group(1)) >= 80
        ),
        "high_memory_detected": (
            bool(memory_match) and int(memory_match.group(1)) >= 85
        )
    }


def analyze_pod_status(problem: str):
    """Identify Kubernetes symptoms from incident text."""

    text = problem.lower()

    detected_issues = []

    if "oomkilled" in text:
        detected_issues.append("OOMKilled")

    if "imagepullbackoff" in text:
        detected_issues.append("ImagePullBackOff")

    if "crashloopbackoff" in text:
        detected_issues.append("CrashLoopBackOff")

    if "pod restarting" in text or "pods restarting" in text:
        detected_issues.append("Repeated pod restarts")

    return {
        "source": "incident_description",
        "detected_issues": detected_issues,
        "issue_detected": len(detected_issues) > 0
    }


def search_devops_knowledge(problem: str):
    """Retrieve relevant troubleshooting knowledge using existing RAG."""

    results = retrieve_knowledge(problem, top_k=4)

    return {
        "source": "devops_knowledge_base",
        "documents_found": len(results),
        "knowledge": results
    }
