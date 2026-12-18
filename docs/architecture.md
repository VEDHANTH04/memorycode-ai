# MemoryCode AI Architecture

## 1. Goals

MemoryCode AI must satisfy two constraints:

1. Produce a useful, structured code review with Groq.
2. Make remembered team context a required part of the review workflow rather than an optional prompt enhancement.

The design keeps persistent team knowledge in Hindsight Cloud and keeps operational application history separate.

## 2. System Context

```mermaid
flowchart LR
    User[Engineer] --> Web[React application]
    Web --> API[FastAPI backend]
    API --> Review[ReviewService]
    API --> Feedback[FeedbackService]
    API --> Memory[HindsightService]
    API --> Log[(SQLite operational log)]
    Review --> Memory
    Review --> Groq[Groq API]
    Feedback --> Memory
    Memory --> Hindsight[Hindsight Cloud bank]
```

### Responsibilities

| Component | Responsibility |
|---|---|
| React application | Editor, review display, feedback controls, memory explorer, demo, status/error UX |
| FastAPI routes | HTTP contracts, request validation, response serialization |
| ReviewService | Recall-before-review orchestration, reflection, result normalization, operational persistence |
| AIService | Groq request, strict JSON prompt, malformed-response handling, provider error translation |
| HindsightService | The only Hindsight client boundary; retain, recall, reflect, list, bank lifecycle |
| FeedbackService | Find the reviewed suggestion, prepare contextual memory, retain feedback, record decision |
| DemoService | Generic review → live retain → personalized review |
| SQLite | Review history, feedback decisions/counters, latest demo snapshot |

## 3. Review Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as FastAPI
    participant R as ReviewService
    participant H as HindsightService
    participant C as Hindsight Cloud
    participant G as Groq

    U->>F: Submit source code
    F->>A: POST /review
    A->>R: Validated review request
    R->>H: RECALL team standards
    H->>C: client.recall(...)
    C-->>H: Relevant memory units
    H-->>R: Normalized memories
    opt Memories exist and reflection enabled
        R->>H: REFLECT applicable standards
        H->>C: client.reflect(...)
        C-->>R: Reflected guidance
    end
    R->>G: Code + memories + reflected guidance
    G-->>R: Structured JSON review
    R-->>A: Normalized ReviewResult
    A-->>F: JSON response + memory mode
    F-->>U: Grouped findings and memories used
```

### Ordering guarantee

Groq is called after recall. The prompt cannot contain a team standard that Hindsight did not return for the current request.

### Failure behavior

- Missing Hindsight key: review continues with general standards, and `memory_mode=disabled`.
- Hindsight recall failure: review continues with general standards, and `memory_mode=unavailable` includes the provider error.
- Missing Groq key: review returns HTTP 503 with `code=groq_not_configured`.
- Groq rate limit: review returns HTTP 429 with `code=groq_rate_limited`.
- Malformed Groq JSON: review returns HTTP 502 with `code=ai_malformed_response`.

The application never converts a failed memory operation into a successful live-memory response.

## 4. Memory Model

### Shared bank

All team knowledge uses `HINDSIGHT_BANK_ID`, default `memorycode-team`. The bank is created lazily by `HindsightService.ensure_bank()` using `create_bank`.

### Memory categories

| Metadata type | Source | Review behavior |
|---|---|---|
| `team_standard` | Explicit preference or demo preference | Direct standard to apply |
| `accepted_preference` | Accepted suggestion with explanation | Positive evidence for a recurring pattern |
| `rejected_context` | Rejected suggestion with explanation | Context only; not automatically recommended again |
| `review_feedback` | General feedback event | Relevant history for future recall |

### Accept semantics

Accepted feedback is stored as positive evidence:

```text
Team accepted a python code review suggestion.
Suggestion: Use parameterized queries.
Team feedback: Use parameterized queries in all database code.
Use this as positive evidence when the same pattern recurs.
```

### Reject semantics

Rejected feedback is intentionally not phrased as a universal rule:

```text
Team rejected a python code review suggestion.
Explanation: This project intentionally builds query strings in this module.
This is review context, not a universal coding rule.
```

This distinction prevents one rejection from permanently suppressing valid future advice.

### RETAIN, RECALL, REFLECT

- `client.retain(...)` stores a meaningful memory with context and string metadata.
- `client.recall(...)` retrieves relevant memory units with a token budget.
- `client.reflect(...)` synthesizes guidance over the recalled evidence.
- `client.list_memories(...)` powers the explorer’s browse mode.

The service also normalizes current SDK response models (`RecallResponse.results`, `ListMemoryUnitsResponse.items`) into stable API schemas.

## 5. Feedback Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as FastAPI
    participant FS as FeedbackService
    participant DB as SQLite
    participant HS as HindsightService
    participant HC as Hindsight Cloud

    U->>F: Accept/reject + explanation
    F->>A: POST /feedback
    A->>FS: Feedback request
    FS->>DB: Load reviewed finding
    FS->>HS: RETAIN contextual memory
    HS->>HC: client.retain(...)
    HC-->>HS: Operation result
    HS-->>FS: Memory ID or explicit error
    FS->>DB: Record decision
    FS-->>A: retained, mode, message
    A-->>F: Feedback result
    F-->>U: Confirmed or explicit failure
```

Operational feedback is recorded locally even when Hindsight is unavailable. The response sets `retained=false` and the applicable mode so the UI never claims that learning was stored remotely.

## 6. API Contract

| Method | Path | Request | Response |
|---|---|---|---|
| GET | `/health` | None | Configuration and integration status |
| POST | `/review` | Language, code, optional project/context | Structured review with memory evidence |
| POST | `/feedback` | Review ID, suggestion ID, decision, explanation | Retention state and explicit message |
| GET | `/memories` | Optional query, language, limit, offset | Normalized memories and live total when available |
| GET | `/reviews` | Limit, offset | Operational history |
| GET | `/stats` | None | Actual application metrics |
| POST | `/demo/compare` | Two code samples and team preferences | Generic and personalized live reviews |
| GET | `/demo/compare` | None | Latest persisted demo snapshot |
| POST | `/preferences` | Explicit standard and optional language | Retention state |

## 7. Frontend Design

- Charcoal/near-black surfaces with subtle borders
- Emerald for healthy operations, orange for warnings, red for failures
- System font for UI and Monaco for code
- No decorative gradients or glass panels
- Responsive sidebar that becomes a mobile navigation drawer
- Shared API error normalization in `src/services/api.js`
- React Router pages for Dashboard, Review, Memories, and Demo

Monaco is bundled locally instead of loaded from a runtime CDN. The editor is configured with a custom `memorycode-dark` theme and the backend never executes submitted code.

## 8. Security

- Secrets exist only in backend environment configuration.
- `VITE_*` values are public by design; no provider key belongs there.
- Code and feedback lengths are bounded by Pydantic.
- No shell, subprocess, evaluation, or import execution path exists for user code.
- Provider output is rendered as text by React.
- CORS origins are explicit and environment-configurable.
- Hindsight SDK authentication is handled by the official client as a Bearer token.

## 9. Testing Strategy

### Automated backend tests

- Health endpoint
- Empty code, invalid language, and empty feedback validation
- Malformed AI response handling
- Missing Hindsight configuration
- Full review → accepted feedback → recall → explorer → stats workflow
- Exact Hindsight SDK operation arguments and normalized responses

### Frontend verification

- ESLint with zero warnings
- Vite production build
- Production dependency audit
- Live Vite startup and HTTP response check

### Live provider verification

With credentials configured, verify:

1. `POST /review` includes recalled memories.
2. `POST /preferences` returns `retained=true`.
3. `GET /memories` shows the retained preference.
4. `POST /feedback` returns `retained=true`.
5. A subsequent similar review recalls the feedback.
6. `POST /demo/compare` shows different generic and personalized memory states.

## 10. Scaling Path

The current MVP uses a shared team bank and one FastAPI process. A production deployment can add:

- Authentication and per-team bank authorization
- Multiple Hindsight banks for environment isolation
- Asynchronous Hindsight retain operations with operation-status tracking
- A queue for provider retries and long-running reflections
- PostgreSQL for operational history if horizontal scale requires it
- Provider telemetry with secret redaction
- Per-language memory filters using Hindsight tags
