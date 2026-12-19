# StackMind

StackMind is an AI-powered incident management backend that helps teams summarize technical incidents, consider possible root causes, inspect related history, and generate safe troubleshooting and prevention recommendations.

## Technology

- Python 3.12
- FastAPI
- Groq API
- `openai/gpt-oss-120b`
- Hindsight integration boundary
- Pydantic
- python-dotenv

## Project structure

```text
StackMind/
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── ai_analyzer.py
│   ├── prompt.py
│   ├── schemas.py
│   ├── hindsight_connector.py
│   └── requirements.txt
├── .env
├── .env.example
├── .gitignore
└── README.md
```

## Installation

Requirements: Python 3.12.

```powershell
cd StackMind
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
```

Copy `.env.example` to `.env` and configure it.

```dotenv
GROQ_API_KEY=your_real_api_key
GROQ_MODEL=openai/gpt-oss-120b
GROQ_TIMEOUT_SECONDS=30
CORS_ORIGINS=http://localhost:8501,http://127.0.0.1:8501
```

Do not commit `.env` or put an API key in source code.

## Start the backend

From the project root:

```powershell
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Open API documentation at `http://localhost:8000/docs`.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Basic service information |
| GET | `/health` | Configuration and integration status |
| POST | `/analyze` | Analyze an incident |
| GET | `/history?limit=50` | Retrieve Hindsight history when Mohitha configures it |

Example `/analyze` request:

```json
{
  "title": "Checkout API latency",
  "description": "The checkout API began returning delayed responses after deployment.",
  "system_name": "Checkout API",
  "error_message": "Request exceeded the upstream timeout"
}
```

## Hindsight integration

The Hindsight API is intentionally not guessed. Mohitha may provide a Python module containing retrieval and storage methods. Set the following environment variables when the actual contract is known:

```dotenv
HINDSIGHT_MODULE=package.module_name
HINDSIGHT_RETRIEVE_METHOD=retrieve_similar_incidents
HINDSIGHT_STORE_METHOD=store_confirmed_incident
```

The retrieval method must accept `incident` and `limit` keyword arguments and return a list. Results must use fields supported by `SimilarIncident`: `title`, `summary`, `similarity_score`, and `resolved_solution`.

Until configured, Hindsight retrieval and history safely return no fabricated results.

## Standalone Hindsight memory module

The root-level `hindsight_memory.py` module provides separate RETAIN, RECALL, and REFLECT operations using the `hindsight-client` package. Configure `HINDSIGHT_BASE_URL` and `HINDSIGHT_API_KEY` in `.env` before using it. It stores memories in the `incident-response-agent` bank.

The module exposes:

- `store_incident()` – Store an incident with its confirmed root cause, solution, and outcome.
- `retrieve_incidents()` – Retrieve remembered incidents matching a search query.
- `get_memory_insights()` – Generate insights from remembered incidents.

Run `python test_hindsight.py` to exercise these operations against the configured Hindsight service. This standalone module is distinct from the backend's `HindsightConnector`, which remains an integration boundary until its adapter contract is configured.

## Testing

Run the Groq model and all three built-in incident samples:

```powershell
python test_groq.py
```

Start the server, then test in PowerShell:

```powershell
Invoke-RestMethod -Uri http://localhost:8000/
Invoke-RestMethod -Uri http://localhost:8000/health
Invoke-RestMethod -Uri "http://localhost:8000/history?limit=10"
```

Test a valid incident (requires `GROQ_API_KEY`):

```powershell
$body = @{
  title = "Checkout API latency"
  description = "The checkout API began returning delayed responses after deployment."
  system_name = "Checkout API"
  error_message = "Request exceeded the upstream timeout"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri http://localhost:8000/analyze -ContentType "application/json" -Body $body
```

Invalid input should return HTTP 422. Missing or failed Groq configuration should return HTTP 503 or 502 with a safe error message.
