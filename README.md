# AI DevOps Agent v1

## Overview

AI DevOps Agent v1 is the first step towards building an operational AI assistant for infrastructure and platform troubleshooting.

The goal of the service is to accept a question together with logs, metrics, or additional context, and return a structured incident analysis.

The current version already provides the core API foundation:

- health endpoint for readiness checks

- analyze endpoint for incident analysis requests

- structured request and response models

- validation for required fields

- severity classification

- local execution with FastAPI and Uvicorn

- Swagger UI for interactive testing

At this stage, the `/analyze` endpoint still returns a placeholder response. The next iteration will integrate the service with the LLM runtime API so that the agent can generate real troubleshooting suggestions based on the provided input.

The long-term vision is to evolve this service into a read-only AI DevOps assistant capable of:

- analysing Kubernetes incidents

- interpreting logs and alerts

- suggesting troubleshooting commands

- explaining Prometheus metrics

- helping with ArgoCD and Helm issues

- using internal documentation through RAG

- supporting day-to-day operational work

This first version focuses only on creating a clean API structure and a strong foundation for future development.

---

## Project Structure

```text

apps/

└── ai_devops_agent/

    ├── main.py

    ├── requirements.txt

    ├── prompts/

    │   └── incident_analysis.txt

    ├── routes/

    ├── services/

    └── models/

        ├── __init__.py

        └── analysis.py

```

---

## Create Virtual Environment

```bash
cd apps/ai_devops_agent

python3 -m venv .venv

```

---

## Activate Virtual Environment

### Bash / Zsh

```bash
source .venv/bin/activate

```

### Fish Shell

```fish
source .venv/bin/activate.fish
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

Current dependencies:

- FastAPI

- Uvicorn

- Pydantic

---

## Run the Application Locally

From the repository root:

### Bash / Zsh

```bash
source apps/ai_devops_agent/.venv/bin/activate

uvicorn apps.ai_devops_agent.main:app --host 0.0.0.0 --port 8080 --reload
```

### Fish Shell

```fish
source apps/ai_devops_agent/.venv/bin/activate.fish
uvicorn apps.ai_devops_agent.main:app --host 0.0.0.0 --port 8080 --reload
```

Explanation:

- `--host 0.0.0.0` exposes the service locally

- `--port 8080` runs the application on port 8080

- `--reload` automatically reloads the application after code changes

Linux quick setup

```bash
cd ~/work/poc-01-llm-inference-platform/apps/ai_devops_agent
python3 -m venv .venv
source .venv/bin/activate.fish
pip install -r requirements.txt
```

Sample prompt for the agent

```fish
kubectl port-forward -n llm svc/llm-runtime 11434:11434

set payload '{
    "question": "Why is my Kubernetes pod restarting?",
    "logs": "Back-off restarting failed container, OOMKilled",
    "metrics": "high memory usage",
    "context": "namespace=dev"
}'

curl -X POST http://localhost:8080/analyze \
     -H "Content-Type: application/json" \
     -d "$payload" | jq
```

---

## Test the Health Endpoint

```bash
curl http://localhost:8080/health
```

Expected response:

```json

{"status":"ok"}

```

---

## Test the Analyze Endpoint

```bash
curl -X POST http://localhost:8080/analyze \\

  -H "Content-Type: application/json" \\

  -d '{

    "question": "Why is ArgoCD repo-server failing?",

    "logs": "dial tcp: lookup argo-cd-argocd-redis: i/o timeout"

  }'

```

Expected response:

```json

{

  "incident_summary": "Incident analysis has not been implemented yet.",

  "key_findings": [

    "Question received: Why is ArgoCD repo-server failing?"

  ],

  "probable_causes": [

    "Unknown"

  ],

  "recommended_checks": [

    "Review the provided logs manually."

  ],

  "suggested_commands": [

    "kubectl get pods -A"

  ],

  "severity": "low"

}

```

---

## Swagger UI

FastAPI automatically exposes Swagger UI documentation.

Open the following URL in a browser:

```text

http://localhost:8080/docs

```

This allows testing endpoints directly from the browser.

---

## Next Planned Step

The next implementation steps are LLP-xxx (to be announced):

- connect the agent to the LLM runtime API

- load prompt templates dynamically

- generate real incident analysis responses

- map model responses into the structured response schema

