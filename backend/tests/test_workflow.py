import pytest
from fastapi.testclient import TestClient

from main import app
from models.schemas import MemorySnapshot
from services.hindsight_service import HindsightService, hindsight_service
from services.storage_service import storage_service


AI_REVIEW = {
    "overall_assessment": "The function has a confirmed input bug and one security risk.",
    "bugs": [
        {
            "id": "bug-1",
            "title": "Unvalidated identifier",
            "description": "The value is concatenated into a query.",
            "severity": "high",
            "category": "bug",
            "confirmed": True,
            "line": 1,
            "suggestion": "Use a parameterized query.",
        }
    ],
    "security_issues": [
        {
            "id": "security-1",
            "title": "Potential injection",
            "description": "Untrusted input reaches a query string.",
            "severity": "critical",
            "category": "security",
            "confirmed": False,
            "suggestion": "Bind query parameters.",
        }
    ],
    "readability_improvements": [],
    "performance_improvements": [],
    "personalized_recommendations": [
        {
            "id": "preference-1",
            "title": "Use descriptive names",
            "description": "The team prefers meaningful variable names.",
            "severity": "low",
            "category": "preference",
            "confirmed": False,
            "suggestion": "Rename the variable.",
        }
    ],
}


@pytest.fixture
def isolated_storage(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(storage_service, "database_path", tmp_path / "memorycode-test.db")
    storage_service._initialize()


def test_review_feedback_recall_and_memory_explorer_flow(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    isolated_storage: None,
) -> None:
    monkeypatch.setattr(HindsightService, "configured", property(lambda self: True))
    recalled = [
        MemorySnapshot(
            id="memory-1",
            text="The team prefers meaningful variable names and clear error handling.",
            type="team_standard",
            language="python",
            metadata={"language": "python"},
        )
    ]

    def fake_recall(*_: object, **__: object) -> list[MemorySnapshot]:
        return recalled

    def fake_reflect(*_: object, **__: object) -> str:
        return "Apply the team's naming and error-handling standards."

    def fake_retain(*_: object, **__: object) -> str:
        return "memory-retained"

    def fake_list(*_: object, **__: object) -> tuple[list[MemorySnapshot], int]:
        return recalled, 1

    def fake_ai_review(*_: object, **__: object) -> dict:
        return AI_REVIEW

    monkeypatch.setattr(hindsight_service, "recall", fake_recall)
    monkeypatch.setattr(hindsight_service, "reflect", fake_reflect)
    monkeypatch.setattr(hindsight_service, "retain", fake_retain)
    monkeypatch.setattr(hindsight_service, "list_memories", fake_list)
    monkeypatch.setattr("services.review_service.ai_service.review_code", fake_ai_review)

    review_response = client.post(
        "/review",
        json={"language": "python", "code": "def f(x):\n    return x"},
    )
    assert review_response.status_code == 201
    review = review_response.json()
    assert review["memory_mode"] == "live"
    assert review["memories_used"][0]["id"] == "memory-1"
    assert review["personalized_recommendations"][0]["id"] == "preference-1"

    feedback_response = client.post(
        "/feedback",
        json={
            "review_id": review["review_id"],
            "suggestion_id": "bug-1",
            "decision": "accepted",
            "feedback": "Use parameterized queries in all database code.",
        },
    )
    assert feedback_response.status_code == 201
    feedback = feedback_response.json()
    assert feedback["retained"] is True
    assert feedback["memory_mode"] == "live"

    second_review_response = client.post(
        "/review",
        json={"language": "python", "code": "def another(value):\n    return value"},
    )
    assert second_review_response.status_code == 201
    assert second_review_response.json()["memories_used"][0]["id"] == "memory-1"

    memories_response = client.get("/memories")
    assert memories_response.status_code == 200
    assert memories_response.json()["memories"][0]["text"].startswith("The team prefers")

    stats_response = client.get("/stats")
    assert stats_response.status_code == 200
    stats = stats_response.json()
    assert stats["total_reviews"] == 2
    assert stats["accepted_suggestions"] == 1
    assert stats["stored_memories"] == 1


def test_demo_comparison_executes_real_service_flow(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    isolated_storage: None,
) -> None:
    monkeypatch.setattr(HindsightService, "configured", property(lambda self: True))
    recalled = [
        MemorySnapshot(
            id="memory-demo",
            text="Prefer clear error handling.",
            type="team_standard",
            language="python",
            metadata={"language": "python"},
        )
    ]

    monkeypatch.setattr(hindsight_service, "recall", lambda *args, **kwargs: recalled)
    monkeypatch.setattr(hindsight_service, "reflect", lambda *args, **kwargs: "Use clear error handling.")
    monkeypatch.setattr(hindsight_service, "retain", lambda *args, **kwargs: "demo-memory")
    monkeypatch.setattr(
        "services.review_service.ai_service.review_code",
        lambda *args, **kwargs: AI_REVIEW,
    )

    response = client.post(
        "/demo/compare",
        json={
            "language": "python",
            "generic_code": "def first():\n    return 1",
            "personalized_code": "def second():\n    return 2",
            "preferences": "Prefer clear error handling.",
        },
    )
    assert response.status_code == 201
    comparison = response.json()
    assert comparison["id"]
    assert comparison["generic_review"]["memory_mode"] == "bypassed"
    assert comparison["personalized_review"]["memory_mode"] == "live"
    assert comparison["memories_retrieved"][0]["id"] == "memory-demo"
    assert "live Hindsight" in comparison["explanation"]

    latest = client.get("/demo/compare")
    assert latest.status_code == 200
    assert latest.json()["id"] == comparison["id"]
