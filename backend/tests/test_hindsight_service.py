from types import SimpleNamespace

import pytest

from models.schemas import MemorySnapshot
from services.hindsight_service import HindsightService


class FakeHindsightClient:
    def __init__(self) -> None:
        self.retained = []
        self.recalls = []
        self.reflects = []

    def create_bank(self, **kwargs):
        return SimpleNamespace(bank_id=kwargs["bank_id"])

    def retain(self, **kwargs):
        self.retained.append(kwargs)
        return SimpleNamespace(operation_id="operation-1")

    def recall(self, **kwargs):
        self.recalls.append(kwargs)
        return SimpleNamespace(
            results=[
                SimpleNamespace(
                    id="memory-1",
                    text="Prefer descriptive names.",
                    type="observation",
                    metadata={"language": "python"},
                )
            ]
        )

    def reflect(self, **kwargs):
        self.reflects.append(kwargs)
        return SimpleNamespace(text="Use the team's naming standard.")

    def list_memories(self, **kwargs):
        return SimpleNamespace(
            items=[SimpleNamespace(id="memory-1", text="Prefer descriptive names.", fact_type="observation")],
            total=1,
        )

    def close(self):
        return None


def test_hindsight_service_uses_documented_sdk_operations(monkeypatch: pytest.MonkeyPatch) -> None:
    service = HindsightService()
    fake = FakeHindsightClient()
    monkeypatch.setattr(HindsightService, "configured", property(lambda self: True))
    service._client = fake

    memory_id = service.retain(
        content="Prefer clear errors.",
        context="Explicit team preference",
        metadata={"memory_type": "team_standard", "language": "python"},
    )
    memories = service.recall("Python error handling standards", language="python")
    reflection = service.reflect("Which standards apply?", "Reviewing Python code")
    listed, total = service.list_memories(limit=10, offset=0)

    assert memory_id == "operation-1"
    assert fake.retained[0]["bank_id"] == "memorycode-team"
    assert fake.retained[0]["content"] == "Prefer clear errors."
    assert fake.recalls[0]["query"].startswith("Python error handling standards")
    assert "python" in fake.recalls[0]["query"]
    assert fake.recalls[0]["max_tokens"] > 0
    assert fake.reflects[0]["query"] == "Which standards apply?"
    assert isinstance(memories[0], MemorySnapshot)
    assert memories[0].metadata["language"] == "python"
    assert reflection == "Use the team's naming standard."
    assert total == 1
    assert listed[0].id == "memory-1"


def test_hindsight_service_never_claims_success_without_configuration() -> None:
    service = HindsightService()
    assert service.configured is False
    assert service.mode.value == "disabled"
