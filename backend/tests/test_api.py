import pytest
from fastapi.testclient import TestClient

from main import app
from services.ai_service import AIService
from services.errors import AIServiceError


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_health_works(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["service"] == "MemoryCode AI"
    assert payload["status"] in {"ok", "degraded"}
    assert "hindsight_bank_id" in payload


def test_empty_code_is_rejected(client: TestClient) -> None:
    response = client.post("/review", json={"language": "python", "code": "   "})
    assert response.status_code == 422


def test_invalid_language_is_rejected(client: TestClient) -> None:
    response = client.post("/review", json={"language": "ruby", "code": "puts true"})
    assert response.status_code == 422


def test_empty_feedback_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/feedback",
        json={
            "review_id": "missing",
            "suggestion_id": "bug-1",
            "decision": "accepted",
            "feedback": "  ",
        },
    )
    assert response.status_code == 422


def test_malformed_ai_json_is_reported() -> None:
    with pytest.raises(AIServiceError) as error:
        AIService._parse_json("not json")
    assert error.value.code == "ai_malformed_response"


def test_malformed_ai_json_is_handled(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_review(**_: object) -> dict:
        raise AIServiceError(
            "Groq returned malformed JSON.",
            code="ai_malformed_response",
            status_code=502,
        )

    monkeypatch.setattr("services.review_service.ai_service.review_code", fake_review)
    response = client.post(
        "/review",
        json={"language": "python", "code": "def hello():\n    return 'hello'"},
    )
    assert response.status_code == 502
    assert response.json()["code"] == "ai_malformed_response"


def test_reviews_and_stats_return_real_counts(client: TestClient) -> None:
    reviews = client.get("/reviews")
    stats = client.get("/stats")
    assert reviews.status_code == 200
    assert stats.status_code == 200
    assert isinstance(reviews.json()["total"], int)
    assert isinstance(stats.json()["total_reviews"], int)


def test_memories_without_key_are_explicit(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("services.hindsight_service.settings.hindsight_api_key", None)
    response = client.get("/memories")
    assert response.status_code == 200
    payload = response.json()
    assert payload["memory_mode"] == "disabled"
    assert payload["total"] is None
    assert "HINDSIGHT_API_KEY" in payload["message"]
