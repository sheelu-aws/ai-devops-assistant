# AI DevOps Incident Assistant

An AI-powered DevOps incident analysis platform built with **Python, FastAPI, Retrieval-Augmented Generation (RAG), and Google Gemini**.

The application analyzes DevOps incidents, identifies their severity, retrieves relevant troubleshooting documentation, and uses an LLM to generate investigation steps, remediation suggestions, and preventive recommendations.

It also provides a web dashboard to monitor incidents and their severity.

---

## 1. Project Overview

In a typical DevOps environment, engineers spend considerable time investigating application failures, Kubernetes issues, infrastructure problems, and production incidents.

This project aims to simplify the initial incident investigation process using AI.

An engineer submits an incident description, and the application:

1. Analyzes the reported problem.
2. Classifies the incident into a category.
3. Assigns a severity level.
4. Searches the internal troubleshooting knowledge base using keyword-based retrieval.
5. Sends the incident details and relevant knowledge to Google Gemini.
6. Generates an AI-powered incident analysis and troubleshooting recommendations.
7. Saves the incident information.
8. Displays incident statistics and history on a dashboard.

**Project goal:** Build a lightweight AI assistant that helps DevOps engineers investigate incidents faster and make troubleshooting more structured.

## 2. Architecture

### High-Level Architecture

```text
                 DevOps Engineer
                        |
                        |
              Submit Incident Details
                        |
                        v
                FastAPI Application
                        |
                        v
               Incident Analysis
                        |
              +---------+---------+
              |                   |
              v                   v
       Severity Detection    RAG Retrieval
              |                   |
              |                   v
              |          Knowledge Base
              |          (Markdown Files)
              |                   |
              +---------+---------+
                        |
                        v
              Incident Context
                        |
                        v
                 Google Gemini
                        |
                        v
              AI-Generated Analysis
                        |
                        v
               Incident Storage
                 (JSON File)
                        |
              +---------+---------+
              |                   |
              v                   v
        REST API Response     Web Dashboard
                                  |
                                  v
                         Incident Monitoring
```

### Architecture Components

| Component | Responsibility |
|---|---|
| FastAPI | Provides REST APIs and serves the dashboard |
| Incident Analyzer | Classifies incidents and determines severity |
| RAG Retrieval | Finds relevant troubleshooting documents |
| Knowledge Base | Stores DevOps troubleshooting documentation |
| Google Gemini | Generates AI-powered incident analysis |
| JSON Storage | Stores incident records |
| Dashboard | Displays incident history and statistics |
| GitHub Actions | Runs automated tests and builds the Docker image |
| Render | Hosts the application |

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| FastAPI | Backend REST API |
| Pydantic | Request data validation |
| Google Gemini | LLM-based incident analysis |
| RAG | Retrieval of relevant troubleshooting knowledge |
| Regular Expressions | Keyword extraction and matching |
| JSON | Incident data storage |
| HTML, CSS, JavaScript | Web dashboard |
| Pytest | Automated testing |
| Docker | Application containerization |
| GitHub | Source code management |
| GitHub Actions | CI/CD workflow |
| GitHub Container Registry | Docker image registry |
| Render | Application hosting |

## 4. Project Features

### 4.1 Incident Analysis

The application accepts incident information such as:

- Application or service name
- Problem description
- Environment (production, development, etc.)

It analyzes the problem and identifies a category and severity.

Example:

```json
{
  "application": "payment-service",
  "problem": "Production application is returning HTTP 503 errors and Kubernetes pods are restarting with OOMKilled status.",
  "environment": "production"
}
```

Example analysis:

```json
{
  "category": "Gateway Error",
  "severity": "Critical"
}
```

The severity classification currently uses keyword-based rules and heuristics.

### 4.2 Severity Classification

The application currently supports the following severity levels:

| Severity | Description |
|---|---|
| Critical | Severe incidents such as production outages or memory exhaustion |
| High | Significant application or infrastructure problems |
| Medium | Problems that do not match the current high or critical rules |

Examples of supported incident categories include:

- Gateway Error
- High CPU Usage
- Memory Issues
- Kubernetes ImagePullBackOff

The classification logic can be extended as more incident scenarios are added.

### 4.3 Retrieval-Augmented Generation (RAG)

The project uses a lightweight RAG implementation to provide relevant DevOps troubleshooting information to the LLM.

The knowledge base is maintained in:

```text
knowledge/
└── devops_troubleshooting.md
```

It currently contains troubleshooting documentation for:

1. HTTP 502 Bad Gateway
2. High CPU Usage
3. Memory Issues
4. Kubernetes ImagePullBackOff

**How RAG works in this project:**

1. The application receives an incident description.
2. The retrieval component extracts keywords from the incident.
3. It compares those keywords against the troubleshooting documents.
4. Important technical symptoms receive additional relevance weight.
5. The most relevant documents are selected.
6. The selected documents are provided as context to Google Gemini.

The current implementation uses keyword matching and weighted scoring. It does not currently use vector embeddings or a vector database.

### 4.4 Google Gemini Integration

Google Gemini is used to generate a detailed incident response.

The LLM receives:

- Incident description
- Application name
- Environment
- Incident category and severity
- Retrieved troubleshooting knowledge

It generates information such as:

- Incident summary
- Possible root causes
- Investigation steps
- Remediation suggestions
- Preventive recommendations

The Gemini API key is configured using an environment variable:

```text
GEMINI_API_KEY
```

The API key must never be committed to the GitHub repository.

If Gemini is unavailable, the application can still save the incident and return a response indicating that AI analysis was unavailable.

### 4.5 Incident Management

Incident records are stored in `incidents.json`.

The application includes functionality to:

- Save new incidents
- Retrieve incident history
- Generate incident statistics
- Track incident categories and severity
- Display incidents on the dashboard

The current implementation uses local JSON file storage rather than a database.

### 4.6 Web Dashboard

The project includes a dashboard for monitoring incident activity.

Dashboard information includes:

- Total incidents
- Production incidents
- High and critical incidents
- Incident categories
- Application-wise incident history

The dashboard periodically refreshes its data to display newly submitted incidents.

## 5. Application API Endpoints

The application exposes the following REST API endpoints.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application welcome message |
| GET | `/health` | Application health check |
| POST | `/incident` | Submit and analyze a new incident |
| GET | `/incidents` | Retrieve saved incidents |
| GET | `/incidents/summary` | Retrieve incident statistics |
| GET | `/dashboard` | Open the web dashboard |

### Interactive API Documentation

FastAPI automatically provides Swagger documentation.

Once the application is running, open:

```text
/docs
```

You can use Swagger UI to submit incidents and test the APIs.

## 6. Repository Structure

```text
ai-devops-assistant/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── retrieval.py
│   └── llm.py
│
├── knowledge/
│   └── devops_troubleshooting.md
│
├── tests/
│   ├── test_main.py
│   ├── test_retrieval.py
│   └── test_llm.py
│
├── dashboard.html
├── requirements.txt
├── Dockerfile
├── README.md
└── .github/
    └── workflows/
        └── [GitHub Actions workflow]
```

### Important Files

**`app/main.py`**

Main FastAPI application. Handles API requests, incident analysis, severity classification, incident storage, and dashboard routes.

**`app/retrieval.py`**

Loads troubleshooting documentation and retrieves relevant knowledge using weighted keyword matching.

**`app/llm.py`**

Integrates the Google Gemini API to generate AI-powered incident responses.

**`knowledge/devops_troubleshooting.md`**

Contains the troubleshooting knowledge used by the retrieval component.

**`dashboard.html`**

Frontend dashboard for viewing incident statistics and incident history.

**`tests/`**

Contains automated tests for the API, retrieval functionality, and LLM integration.

**`Dockerfile`**

Defines how to package the FastAPI application into a Docker container.

## 7. Running the Project Locally

### Prerequisites

- Python 3.12
- Git
- A Google Gemini API key

### Step 1: Clone the repository

```bash
git clone https://github.com/sheelu-aws/ai-devops-assistant.git

cd ai-devops-assistant
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the Gemini API key

On Linux:

```bash
export GEMINI_API_KEY="your_api_key"
```

On Windows PowerShell:

```powershell
$env:GEMINI_API_KEY="your_api_key"
```

Do not put your actual API key in source code or commit it to GitHub.

### Step 5: Start the application

```bash
python -m uvicorn app.main:app --reload
```

Open the following URLs:

- Application: `http://127.0.0.1:8000/`
- Swagger documentation: `http://127.0.0.1:8000/docs`
- Dashboard: `http://127.0.0.1:8000/dashboard`

## 8. Running Automated Tests

The project uses Pytest for automated testing.

Install Pytest if it is not already installed:

```bash
pip install pytest
```

Run all tests:

```bash
python -m pytest -v
```

Run only API tests:

```bash
python -m pytest -v tests/test_main.py
```

Run retrieval tests:

```bash
python -m pytest -v tests/test_retrieval.py
```

The Gemini integration test requires a configured API key and is designed to run through the appropriate test workflow.

## 9. Docker

The project includes a Dockerfile to containerize the application.

Build the Docker image:

```bash
docker build -t ai-devops-assistant .
```

Run the container:

```bash
docker run -p 10000:10000 \
  -e GEMINI_API_KEY="your_api_key" \
  ai-devops-assistant
```

Open:

```text
http://localhost:10000/docs
```

The container listens on port 10000 by default, with support for the hosting platform's `PORT` environment variable.

## 10. CI/CD Pipeline

GitHub Actions is used to automate project validation and Docker image building.

The workflow is configured to run on:

- Push events to the main branch
- Pull requests targeting the main branch
- Manual workflow execution

### CI/CD Workflow

```text
             Developer
                 |
                 v
           Push Code to GitHub
                 |
                 v
            GitHub Actions
                 |
                 v
          Install Dependencies
                 |
                 v
             Run Pytest
                 |
          +------+------+
          |             |
        Failed        Passed
          |             |
          v             v
      Stop Pipeline   Docker Build
                        |
                        v
                  GitHub Container
                      Registry
                        |
                        v
                  Image Published
```

The workflow validates the application through automated tests and builds the Docker image.

Render hosting is configured separately from the GitHub Actions workflow. A successful GitHub Actions run should not by itself be treated as confirmation that a new Render deployment is live.

## 11. Deployment

The application is hosted on Render.

**Live application:**

https://ai-devops-assistant-3nt8.onrender.com/

**Dashboard:**

https://ai-devops-assistant-3nt8.onrender.com/dashboard

**Swagger API documentation:**

https://ai-devops-assistant-3nt8.onrender.com/docs

The application uses the `GEMINI_API_KEY` environment variable configured in the hosting environment.

### Deployment considerations

The current deployment uses a free hosting service. Free instances may sleep after periods of inactivity, so the first request after inactivity can take longer.

The application currently uses local JSON file storage. On hosting platforms with ephemeral filesystems, incident history may not survive restarts, redeployments, or instance replacement.

A persistent database or persistent disk is recommended for production use.

## 12. Security Considerations

The following practices should be followed:

- Store API keys in environment variables or platform secrets.
- Never commit `.env` files containing secrets.
- Use GitHub Actions Secrets for CI/CD credentials.
- Avoid exposing sensitive infrastructure details in incident descriptions.
- Restrict access to production incident information.
- Apply authentication and authorization before using the dashboard or APIs in a production environment.

## 13. Current Limitations

This project is a learning and demonstration project. It is not yet a fully autonomous production incident management platform.

Current limitations include:

1. Incident classification is based on keyword rules and heuristics.
2. RAG retrieval uses keyword matching rather than semantic vector search.
3. The knowledge base currently covers four common DevOps troubleshooting scenarios.
4. Incident data is stored in a local JSON file rather than a persistent database.
5. The application does not automatically execute remediation commands.
6. The application does not currently integrate with monitoring systems such as Prometheus, Grafana, or Datadog.
7. Authentication and role-based access control are not yet implemented.

## 14. Future Enhancements

Potential improvements include:

- Implement semantic search using sentence embeddings.
- Integrate a vector database for scalable RAG.
- Add PostgreSQL for persistent incident storage.
- Integrate Prometheus and Grafana for monitoring data.
- Add Kubernetes cluster health checks.
- Integrate alerts from monitoring systems.
- Implement incident deduplication and correlation.
- Add incident history, filtering, and search.
- Add authentication and role-based access control.
- Explore AI agent workflows for guided remediation.
- Add human approval before executing remediation actions.
- Expand the knowledge base with additional DevOps scenarios.

## 15. Learning Outcomes

This project brings together several practical DevOps and AI engineering concepts:

- Building REST APIs with FastAPI
- Python application development
- Implementing a basic RAG pipeline
- Integrating an LLM using Google Gemini
- Working with troubleshooting knowledge bases
- Writing automated tests using Pytest
- Containerizing applications with Docker
- Automating validation and image builds with GitHub Actions
- Deploying applications using Render
- Building a monitoring dashboard

## 16. Author and Repository

**Project:** AI DevOps Incident Assistant

**GitHub Repository:**

https://github.com/sheelu-aws/ai-devops-assistant

**Live Application:**

https://ai-devops-assistant-3nt8.onrender.com/

---

*This project is continuously evolving as new AI, RAG, and DevOps capabilities are introduced.*
