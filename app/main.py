from app.llm import generate_incident_response
from app.agent import run_investigation
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from datetime import datetime, timezone
from pathlib import Path
from app.llm import generate_incident_response

import json
import os
import threading
import uuid
from app.retrieval import retrieve_knowledge
APP_NAME = os.getenv(
    "APP_NAME",
    "AI DevOps Incident Assistant"
)

APP_VERSION = os.getenv(
    "APP_VERSION",
    "0.3.0"
)

DATA_DIR = Path(os.getenv("DATA_DIR", "/app/data"))
INCIDENTS_FILE = DATA_DIR / "incidents.json"
storage_lock = threading.Lock()

app = FastAPI(
    title=APP_NAME,
    description=(
        "An AI-powered assistant for managing "
        "and resolving DevOps incidents."
    ),
    version=APP_VERSION
)


class Incident(BaseModel):
    application: str
    problem: str
    environment: str


def load_incidents():
    if not INCIDENTS_FILE.exists():
        return []

    try:
        with INCIDENTS_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("Incident history must be a JSON list.")

        return data

    except (OSError, json.JSONDecodeError, ValueError) as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to read incident history."
        ) from exc


def save_incidents(incidents):
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        temporary_file = INCIDENTS_FILE.with_suffix(".tmp")

        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(incidents, file, indent=2)
            file.flush()
            os.fsync(file.fileno())

        temporary_file.replace(INCIDENTS_FILE)

    except OSError as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to save incident history."
        ) from exc



def analyze_incident(problem: str):
    problem_lower = problem.lower()

    # Step 1: Identify critical production incidents
    critical_keywords = [
        "complete production outage",
        "production outage",
        "complete outage",
        "all transactions are failing",
        "all requests are failing",
        "service is down",
        "total outage",
        "oomkilled",
        "out of memory",
        "memory exhaustion"
    ]

    is_critical = any(
        keyword in problem_lower
        for keyword in critical_keywords
    )

    # Step 2: Gateway and HTTP errors
    if any(keyword in problem_lower for keyword in [
        "502",
        "bad gateway",
        "gateway cannot connect",
        "gateway cannot reach",
        "backend unavailable",
        "backend not responding",
        "503",
        "service unavailable"
    ]):
        return {
            "category": "Gateway Error",
            "severity": "Critical" if is_critical else "High",
            "possible_causes": [
                "Backend service is unavailable",
                "Application is returning errors",
                "Proxy or ingress configuration issue"
            ],
            "recommended_actions": [
                "Check application Pod status",
                "Review application logs",
                "Verify Service endpoints and ports",
                "Check Ingress or proxy configuration"
            ]
        }

    # Step 3: High CPU
    if any(keyword in problem_lower for keyword in [
        "cpu",
        "high load",
        "high utilization",
        "processor usage"
    ]):
        return {
            "category": "High CPU",
            "severity": "Critical" if is_critical else "High",
            "possible_causes": [
                "Heavy application workload",
                "Inefficient code or repeated requests",
                "Insufficient CPU resources"
            ],
            "recommended_actions": [
                "Check kubectl top pods",
                "Review application metrics and logs",
                "Inspect CPU requests and limits",
                "Check HPA scaling status"
            ]
        }

    # Step 4: Memory issues
    if any(keyword in problem_lower for keyword in [
        "out of memory",
        "oom",
        "oomkilled",
        "memory leak",
        "memory usage",
        "memory limit"
    ]):
        return {
            "category": "Memory Issue",
            "severity": "Critical",
            "possible_causes": [
                "Application memory usage is too high",
                "Container memory limit was exceeded"
            ],
            "recommended_actions": [
                "Check Pod restart counts",
                "Inspect Pod events",
                "Review memory usage and limits",
                "Investigate possible memory leaks"
            ]
        }

    # Step 5: Kubernetes image pull errors
    if any(keyword in problem_lower for keyword in [
        "imagepullbackoff",
        "errimagepull",
        "image pull failed",
        "cannot pull image",
        "failed to pull image"
    ]):
        return {
            "category": "Image Pull Error",
            "severity": "High",
            "possible_causes": [
                "Container image does not exist",
                "Incorrect image name or tag",
                "Registry authentication failure",
                "Network connectivity issue"
            ],
            "recommended_actions": [
                "Run kubectl describe pod",
                "Verify image name and tag",
                "Check registry credentials",
                "Verify container registry connectivity"
            ]
        }

    # Step 6: Unknown incident
    return {
        "category": "Unknown Incident",
        "severity": "Medium",
        "possible_causes": [
            "The problem needs further investigation"
        ],
        "recommended_actions": [
            "Review application logs",
            "Check Pod status and events",
            "Inspect service and resource metrics"
        ]
    }

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    dashboard_file = Path(__file__).parent / "dashboard.html"

    return HTMLResponse(
        content=dashboard_file.read_text(encoding="utf-8")
    )
@app.get("/")
def home():
    return {
        "message": "AI DevOps Incident Assistant is running."
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/investigate")
def investigate_incident(incident: Incident):

    analysis = analyze_incident(incident.problem)

    try:
        investigation_report = run_investigation(
            incident=incident.model_dump(),
            analysis=analysis
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Investigation agent could not complete the investigation."
        ) from exc

    return {
        "message": "DevOps investigation completed",
        "application": incident.application,
        "environment": incident.environment,
        "analysis": analysis,
        "investigation_report": investigation_report
    }


@app.post("/incident")
def create_incident(incident: Incident):

    analysis = analyze_incident(incident.problem)
    
    retrieved_knowledge = retrieve_knowledge(
        incident.problem
    )

    # Generate AI response using Gemini
    try:
        ai_response = generate_incident_response(
            incident=incident.model_dump(),
            analysis=analysis,
            retrieved_knowledge=retrieved_knowledge
        )
        ai_status = "success"

    except Exception:
        ai_response = None
        ai_status = "unavailable"

    with storage_lock:
        incidents = load_incidents()

        record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "application": incident.application,
            "problem": incident.problem,
            "environment": incident.environment,
            "analysis": analysis,
            "ai_response": ai_response,
            "ai_status": ai_status
        }

        incidents.append(record)
        save_incidents(incidents)

    return {
        "message": "Incident analyzed and saved",
        "incident": record,
        "retrieved_knowledge": retrieved_knowledge,
        "ai_response": ai_response,
        "ai_status": ai_status
    }




@app.get("/incidents")
def get_incidents(
    environment: str | None = None,
    category: str | None = None,
    severity: str | None = None
):
    with storage_lock:
        incidents = load_incidents()

    if environment:
        incidents = [
            incident for incident in incidents
            if incident["environment"].lower() == environment.lower()
        ]

    if category:
        incidents = [
            incident for incident in incidents
            if incident["analysis"]["category"].lower() == category.lower()
        ]
    if severity:
        incidents = [
            incident for incident in incidents
            if incident["analysis"].get("severity", "").lower()
            == severity.lower()
        ]

    return {
        "count": len(incidents),
        "incidents": incidents
    }

@app.get("/incidents/summary")
def get_incident_summary():
    with storage_lock:
        incidents = load_incidents()

    category_counts = {}
    environment_counts = {}
    severity_counts = {}
    application_counts = {}

    for incident in incidents:
        
        category = incident["analysis"]["category"]
        environment = incident["environment"]
        application = incident["application"]
        application_counts[application] = (
            application_counts.get(application, 0) + 1
        )
        category_counts[category] = category_counts.get(category, 0) + 1

        environment = environment.lower()
        environment_counts[environment] = (
            environment_counts.get(environment, 0) + 1
        )
        severity = incident["analysis"].get("severity", "Unknown")
        severity = severity.title()
        severity_counts[severity] = (
            severity_counts.get(severity, 0) + 1
        )

    production_count = sum(
        1 for incident in incidents
        if incident["environment"].lower() == "production"
    )

    return {
    "total_incidents": len(incidents),
    "production_incidents": production_count,
    "by_category": category_counts,
    "by_environment": environment_counts,
    "by_severity": severity_counts,
    "by_application": application_counts
}
