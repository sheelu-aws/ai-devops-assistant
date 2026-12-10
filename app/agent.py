# Autonomous DevOps Investigation Agent
import os

from google import genai
from google.genai import types

from app.llm import MODEL_NAME
from app.agent_tools import (
    analyze_metrics,
    analyze_pod_status,
    search_devops_knowledge,
)


def run_investigation(incident: dict, analysis: dict):
    """Run an AI-powered DevOps incident investigation."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured.")

    client = genai.Client(api_key=api_key)

    problem = incident.get("problem", "")
    application = incident.get("application", "Unknown")
    environment = incident.get("environment", "Unknown")

    prompt = f"""
You are an experienced DevOps incident investigation agent.

Your task is to investigate the reported incident using
the Python tools available to you.

INCIDENT DETAILS:
Application: {application}
Environment: {environment}
Problem: {problem}

INITIAL INCIDENT ANALYSIS:
{analysis}

AVAILABLE INVESTIGATION TOOLS:

1. analyze_metrics
   Identifies CPU and memory symptoms in the incident description.

2. analyze_pod_status
   Identifies Kubernetes pod-related symptoms.

3. search_devops_knowledge
   Retrieves relevant troubleshooting documentation.

INSTRUCTIONS:

1. Decide which tools are relevant to this incident.
2. Call the relevant tools to collect investigation evidence.
3. Evaluate the results returned by the tools.
4. Identify the most likely root causes.
5. Recommend investigation and remediation steps.
6. Clearly distinguish confirmed evidence from hypotheses.
7. Never claim that you checked live infrastructure.
   The tools currently analyze incident text and local knowledge only.
8. Do not execute remediation commands or modify infrastructure.

Return your investigation report using these sections:

INCIDENT SUMMARY
INVESTIGATION FINDINGS
LIKELY ROOT CAUSES
RECOMMENDED ACTIONS
PREVENTION RECOMMENDATIONS
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[
                analyze_metrics,
                analyze_pod_status,
                search_devops_knowledge,
            ],
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    maximum_remote_calls=4
                )
            ),
        ),
    )

    if not response.text:
        raise RuntimeError(
            "Gemini returned an empty investigation response."
        )

    return response.text
