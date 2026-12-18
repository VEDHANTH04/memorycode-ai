# MemoryCode AI

**Code Review That Remembers.**

MemoryCode AI is a persistent-memory code review platform for engineering teams. It recalls team standards and previous feedback through Hindsight Cloud before every Groq review, then turns accepted and rejected suggestions into useful future context.

The application is a functional FastAPI + React MVP with a real Hindsight Python SDK integration, structured AI reviews, feedback learning, a memory explorer, and a live before-and-after demonstration.

## Problem

Ordinary AI reviewers start every interaction from zero. They can explain generic best practices, but they do not know:

- Which conventions this team actually follows
- Which suggestions the team accepted or rejected
- Which recurring mistakes the team wants corrected
- Whether a previously rejected suggestion should be raised again
- How a review should change after the team teaches the agent

Adding more context to one prompt does not solve this. It creates a temporary context window rather than durable team memory.

## Solution

MemoryCode AI uses [Hindsight](https://docs.hindsight.ai/cloud/python-sdk/) as its persistent memory layer:

1. **RETAIN** stores explicit standards, accepted feedback, rejected-feedback context, and demonstration preferences in a shared Hindsight bank.
2. **RECALL** retrieves relevant team memory before a review is generated.
3. **REFLECT** reasons over the recalled context when memories are available.
4. Groq receives the source code plus the retrieved standards and returns a structured review.
5. The user accepts or rejects a suggestion with an explanation.
6. The feedback service prepares a meaningful memory and stores it through Hindsight for later reviews.

This makes the difference visible: MemoryCode does not merely remember text. It remembers why a recommendation was accepted or rejected and uses that history to calibrate later reviews.

## Features

### Dashboard

- Live review count and recent review history
- Live Hindsight memory count when Hindsight is available
- Accepted and rejected feedback counts
- Explicit Groq/Hindsight integration status
- Quick action to start a review
- No fabricated statistics or review activity

### Code Review Workspace

- Python and JavaScript modes
- Locally bundled Monaco Editor with a custom dark theme
- Structured AI output for:
  - Overall assessment
  - Confirmed bugs
  - Potential security issues
  - Readability improvements
  - Performance improvements
  - Personalized recommendations
  - Memories used
- Clear confirmed-versus-potential labels
- Never executes submitted code

### Feedback Learning

- Accept or reject each finding
- Required explanation for every decision
- Accepted feedback retained as positive evidence
- Rejected feedback retained as context, not as an automatic permanent rule
- Language and review-context metadata attached to each memory

### Memory Explorer

- View stored standards, preferences, observations, and feedback
- Search with Hindsight recall
- Filter by programming language
- Inspect memory type, language, metadata, and ID
- Explicitly retain a new team preference
- Clear disabled/unavailable states when Hindsight cannot be reached

### Before-and-After Demo

The **Memory Demo** page performs a real three-step workflow:

1. Reviews generic code without team memory.
2. Retains an explicit team preference through Hindsight.
3. Reviews different code after Hindsight recall and reflect.

The page displays the generic result, personalized result, retrieved memories, and an explanation of the difference. It never substitutes simulated memory for a failed Hindsight call.

## Architecture

```text
React + Vite + Tailwind + Monaco
              │
              │ HTTP / JSON
              ▼
FastAPI routes and Pydantic validation
              │
              ├── ReviewService ──► Groq openai/gpt-oss-120b
              │          │
              │          └──► HindsightService ──► Hindsight Cloud
              │                    ├── RETAIN
              │                    ├── RECALL
              │                    └── REFLECT
              │
              ├── FeedbackService ─► HindsightService
              └── SQLite operational log
                    └── review history, feedback decisions, demo snapshots
```

SQLite stores operational application records such as review history and feedback counters. It is **not** the memory layer and does not store the team’s recalled knowledge. Coding standards and learning memories are stored only in Hindsight.

See [`docs/architecture.md`](docs/architecture.md) for the full design.

## Technology

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite 6, Tailwind CSS 3, Lucide React, Monaco Editor |
| Backend | Python 3.11+, FastAPI, Uvicorn, Pydantic 2, Pydantic Settings |
| AI | Groq Python SDK, `openai/gpt-oss-120b` |
| Memory | Hindsight Cloud, official `hindsight-client` Python SDK |
| Operational data | Python standard-library SQLite |
| Tests | pytest, FastAPI TestClient, ESLint, Vite production build |

## Project Structure

```text
memorycode-ai/
├── backend/
│   ├── main.py
│   ├── config.py
│   ├── routes/
│   │   ├── demo.py
│   │   ├── insights.py
│   │   └── reviews.py
│   ├── services/
│   │   ├── ai_service.py
│   │   ├── demo_service.py
│   │   ├── feedback_service.py
│   │   ├── hindsight_service.py
│   │   ├── review_service.py
│   │   └── storage_service.py
│   ├── models/
│   │   └── schemas.py
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── monaco.js
│   │   └── App.jsx
│   ├── package.json
│   └── .env.example
├── docs/
│   └── architecture.md
├── .gitignore
└── README.md
```

## Installation

### Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer
- A Groq API key
- A Hindsight Cloud API key

### 1. Configure the backend

```powershell
cd memorycode-ai
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Set these values in `backend/.env`:

```dotenv
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_BASE_URL=https://api.hindsight.ai
HINDSIGHT_BANK_ID=memorycode-team
```

The bank ID is configurable. Use a stable shared bank for one team and a different bank ID for another team or environment.

### 2. Install the frontend

In a second terminal:

```powershell
cd memorycode-ai\frontend
npm install
Copy-Item .env.example .env
```

`VITE_API_URL` defaults to `http://localhost:8000`. Change it if the backend runs elsewhere.

### 3. Start both applications

Backend:

```powershell
cd memorycode-ai\backend
..\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Frontend:

```powershell
cd memorycode-ai\frontend
npm run dev
```

Open:

- Application: `http://localhost:5173`
- API documentation: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/health`

## Environment Variables

### Backend

| Variable | Required | Default | Purpose |
|---|---:|---|---|
| `GROQ_API_KEY` | Yes | None | Authenticates AI review requests. Never sent to the frontend. |
| `GROQ_MODEL` | No | `openai/gpt-oss-120b` | Groq model used for structured reviews. |
| `HINDSIGHT_API_KEY` | Yes | None | Authenticates Hindsight Cloud calls as a Bearer token through the SDK. |
| `HINDSIGHT_BASE_URL` | No | `https://api.hindsight.ai` | Official Hindsight Cloud API base URL. |
| `HINDSIGHT_BANK_ID` | No | `memorycode-team` | Shared team memory bank. |
| `HINDSIGHT_RECALL_MAX_TOKENS` | No | `4096` | Token budget for recalled memory. |
| `HINDSIGHT_RECALL_BUDGET` | No | `mid` | Hindsight retrieval budget (`low`, `mid`, or `high`). |
| `ENABLE_HINDSIGHT_REFLECT` | No | `true` | Enables reflection over recalled memories during reviews. |
| `DATABASE_PATH` | No | `./memorycode.db` | Operational SQLite review/feedback history. |
| `CORS_ORIGINS` | No | Local Vite origins | Comma-separated browser origins. |
| `MAX_CODE_LENGTH` | No | `50000` | Maximum accepted source-code characters. |
| `LOG_LEVEL` | No | `INFO` | Backend log level. |

### Frontend

| Variable | Required | Default | Purpose |
|---|---:|---|---|
| `VITE_API_URL` | No | `http://localhost:8000` | Public backend base URL. Secrets must never be placed here. |

## Hindsight Integration

MemoryCode uses the official Python SDK from `hindsight-client` and the documented Cloud endpoint `https://api.hindsight.ai`.

`backend/services/hindsight_service.py` is the only module that constructs the Hindsight client or performs memory operations.

### RETAIN

```python
client.retain(
    bank_id=settings.hindsight_bank_id,
    content=meaningful_memory,
    context=review_context,
    metadata={
        "memory_type": "review_feedback",
        "language": "python",
        "decision": "accepted",
    },
)
```

The service creates the configured bank lazily with `create_bank` before its first memory operation.

### RECALL

```python
result = client.recall(
    bank_id=settings.hindsight_bank_id,
    query=review_context_query,
    max_tokens=settings.hindsight_recall_max_tokens,
    budget=settings.hindsight_recall_budget,
)
```

Recall happens before the Groq request. The review response includes the actual memories used.

### REFLECT

```python
response = client.reflect(
    bank_id=settings.hindsight_bank_id,
    query="Which remembered team standards should be applied to this code review?",
    context=review_context,
    budget=settings.hindsight_recall_budget,
)
```

Reflection runs when recall returns memories and `ENABLE_HINDSIGHT_REFLECT=true`.

### Memory Explorer

The explorer uses `list_memories` for browsing and `recall` for relevance search. It never replaces a live Hindsight failure with local memories.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Service and integration configuration status |
| `POST` | `/review` | Recall memory, reflect, generate a structured review, and save operational history |
| `POST` | `/feedback` | Accept/reject a suggestion and retain meaningful feedback context |
| `GET` | `/memories` | Browse or recall Hindsight memories |
| `GET` | `/reviews` | Return operational review history |
| `GET` | `/stats` | Return live application metrics and memory status |
| `GET` | `/demo/compare` | Return the most recent demo comparison |
| `POST` | `/demo/compare` | Execute the live generic → retain → personalized workflow |
| `POST` | `/preferences` | Retain an explicit team standard or preference |

All request models are documented automatically in Swagger UI at `/docs`.

## Demo Instructions

1. Start the backend and frontend with valid Groq and Hindsight keys.
2. Open **Memory Demo**.
3. Leave the generic code, personalized code, and preference fields as provided.
4. Select **Run memory comparison**.
5. Observe:
   - The generic review, generated without team memory
   - The preference retained through Hindsight
   - The memories retrieved by Hindsight for the personalized review
   - The personalized review and explanation
6. Open **Memory Explorer** and search for the retained preference.
7. Open **Review workspace**, submit new code, and confirm the relevant standard appears under **Memories used**.
8. Accept or reject a suggestion with an explanation, then review similar code again.

## Testing

Backend:

```powershell
cd memorycode-ai\backend
..\.venv\Scripts\python.exe -m pytest -q
```

Frontend:

```powershell
cd memorycode-ai\frontend
npm run lint
npm run build
npm audit --omit=dev
```

The automated suite covers:

- Health response
- Request validation and empty code/feedback
- Invalid language rejection
- Malformed AI JSON handling
- Missing Hindsight configuration
- Full review → feedback → recall → explorer → statistics workflow
- Exact use of the documented Hindsight SDK retain, recall, reflect, and list operations

Live provider tests require valid Groq and Hindsight credentials. If either key is absent or a provider is unreachable, the API reports the failure explicitly and never returns a fabricated success.

## Security

- API keys are loaded only by the backend from environment variables.
- `.env` files and SQLite databases are excluded from Git.
- The frontend contains no provider secrets.
- Submitted code is length-limited and never executed.
- React renders provider output as text, not injected HTML.
- Provider errors expose actionable messages but no credentials.
- CORS is restricted by environment configuration.
- Rejected suggestions remain contextual and are not promoted to universal rules.

## Screenshots

The following product views are implemented and can be captured after running the application:

1. **Dashboard** — live metrics, memory status, and review history
2. **Review workspace** — Monaco editor with structured results and per-finding feedback
3. **Memory explorer** — live Hindsight memories and explicit preference retention
4. **Before-and-after demo** — generic and personalized reviews side by side

Suggested local capture locations: `docs/screenshots/dashboard.png`, `docs/screenshots/review.png`, `docs/screenshots/memories.png`, and `docs/screenshots/demo.png`.

## Team Contribution

| Area | Responsibilities | Contributor |
|---|---|---|
| Backend & API | FastAPI routes, Pydantic contracts, service boundaries, error handling | Add team member |
| Hindsight memory | Retain/recall/reflect integration, bank lifecycle, feedback semantics | Add team member |
| AI review engine | Groq prompting, structured output validation, confirmed-versus-potential policy | Add team member |
| Frontend & UX | React application, Tailwind design system, Monaco integration, responsive layouts | Add team member |
| QA & documentation | Automated tests, live provider verification, demo script, README | Add team member |

## Known Limitations

- Live Groq and Hindsight verification requires credentials; this repository does not include secrets.
- Hindsight Cloud is the authoritative memory source. The local SQLite history does not reproduce the team memory bank.
- The AI can make mistakes. Findings marked as potential require human validation, and no result guarantees correctness or security.
- The MVP uses a shared bank without authentication or per-user isolation.
- The demo persists its preference each time it runs; Hindsight observation consolidation is expected to consolidate repeated evidence.
