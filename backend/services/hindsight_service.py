import json
import logging
from typing import Any

from hindsight_client import Hindsight

from config import settings
from models.schemas import MemoryMode, MemorySnapshot
from services.errors import HindsightError

logger = logging.getLogger(__name__)


class HindsightService:
    def __init__(self) -> None:
        self.bank_id = settings.hindsight_bank_id
        self._client: Hindsight | None = None
        self._bank_ready = False

    @property
    def configured(self) -> bool:
        return bool(settings.hindsight_api_key)

    @property
    def mode(self) -> MemoryMode:
        return MemoryMode.live if self.configured else MemoryMode.disabled

    def _get_client(self) -> Hindsight:
        if not self.configured:
            raise HindsightError(
                "HINDSIGHT_API_KEY is not configured. Persistent memory is disabled.",
                code="hindsight_not_configured",
                status_code=503,
            )
        if self._client is None:
            self._client = Hindsight(
                base_url=settings.hindsight_base_url,
                api_key=settings.hindsight_api_key,
                timeout=60.0,
            )
        return self._client

    def ensure_bank(self) -> None:
        if self._bank_ready:
            return
        client = self._get_client()
        try:
            client.create_bank(
                bank_id=self.bank_id,
                name="MemoryCode Team Memory",
                background=(
                    "Shared memory for coding standards, team preferences, accepted and rejected "
                    "review feedback, and recurring code review patterns."
                ),
            )
        except Exception as exc:
            message = str(exc)
            status_code = getattr(exc, "status_code", None)
            if (
                status_code != 409
                and "already exists" not in message.lower()
                and "409" not in message
            ):
                raise self._translate_error(exc) from exc
        self._bank_ready = True

    def retain(
        self,
        content: str,
        context: str,
        metadata: dict[str, Any] | None = None,
    ) -> str | None:
        client = self._get_client()
        try:
            self.ensure_bank()
            result = client.retain(
                bank_id=self.bank_id,
                content=content,
                context=context,
                metadata=metadata or {},
            )
            return self._extract_id(result)
        except HindsightError:
            raise
        except Exception as exc:
            raise self._translate_error(exc) from exc

    def recall(
        self,
        query: str,
        language: str | None = None,
        limit: int = 12,
    ) -> list[MemorySnapshot]:
        client = self._get_client()
        try:
            self.ensure_bank()
            effective_query = query
            if language:
                effective_query = f"{query} Related programming language: {language}."
            result = client.recall(
                bank_id=self.bank_id,
                query=effective_query,
                max_tokens=settings.hindsight_recall_max_tokens,
                budget=settings.hindsight_recall_budget,
            )
            return [self._to_snapshot(item, language, "recall") for item in self._extract_items(result)]
        except HindsightError:
            raise
        except Exception as exc:
            raise self._translate_error(exc) from exc

    def reflect(self, query: str, context: str) -> str:
        client = self._get_client()
        try:
            self.ensure_bank()
            response = client.reflect(
                bank_id=self.bank_id,
                query=query,
                context=context,
                budget=settings.hindsight_recall_budget,
            )
            text = getattr(response, "text", None)
            if not text and isinstance(response, dict):
                text = response.get("text")
            if not text:
                raise HindsightError("Hindsight reflect returned an empty response.")
            return str(text)
        except HindsightError:
            raise
        except Exception as exc:
            raise self._translate_error(exc) from exc

    def list_memories(
        self,
        limit: int = 50,
        offset: int = 0,
        query: str | None = None,
        language: str | None = None,
    ) -> tuple[list[MemorySnapshot], int | None]:
        if query:
            memories = self.recall(query=query, language=language, limit=limit)
            return memories, len(memories)
        client = self._get_client()
        try:
            self.ensure_bank()
            result = client.list_memories(
                bank_id=self.bank_id,
                limit=limit,
                offset=offset,
            )
            items = self._extract_items(result)
            total = getattr(result, "total", None)
            if total is None and isinstance(result, dict):
                total = result.get("total")
            snapshots = [self._to_snapshot(item, language, "recall") for item in items]
            if language:
                snapshots = [
                    snapshot
                    for snapshot in snapshots
                    if snapshot.language == language
                    or snapshot.metadata.get("language") == language
                ]
                total = len(snapshots)
            return snapshots, int(total) if total is not None else None
        except HindsightError:
            raise
        except Exception as exc:
            raise self._translate_error(exc) from exc

    def close(self) -> None:
        if self._client is not None:
            try:
                self._client.close()
            finally:
                self._client = None

    @staticmethod
    def _extract_items(result: Any) -> list[Any]:
        items = getattr(result, "results", None)
        if items is None and isinstance(result, dict):
            items = result.get("results") or result.get("items")
        if items is None:
            items = getattr(result, "items", [])
        return list(items or [])

    @staticmethod
    def _extract_id(result: Any) -> str | None:
        for name in ("memory_id", "id", "operation_id"):
            value = getattr(result, name, None)
            if value is None and isinstance(result, dict):
                value = result.get(name)
            if value:
                return str(value)
        return None

    @staticmethod
    def _to_snapshot(item: Any, language: str | None, source: str) -> MemorySnapshot:
        if isinstance(item, str):
            return MemorySnapshot(text=item, language=language, source=source)
        if isinstance(item, dict):
            text = item.get("text") or item.get("content") or json.dumps(item, default=str)
            memory_type = item.get("type") or item.get("memory_type") or "unknown"
            metadata = item.get("metadata") if isinstance(item.get("metadata"), dict) else {}
            item_id = item.get("id") or item.get("memory_id")
            item_language = item.get("language") or metadata.get("language")
        else:
            text = getattr(item, "text", None) or getattr(item, "content", None) or str(item)
            memory_type = (
                getattr(item, "type", None)
                or getattr(item, "memory_type", None)
                or getattr(item, "fact_type", None)
                or "unknown"
            )
            raw_metadata = getattr(item, "metadata", None)
            metadata = raw_metadata if isinstance(raw_metadata, dict) else {}
            item_id = getattr(item, "id", None) or getattr(item, "memory_id", None)
            item_language = getattr(item, "language", None) or metadata.get("language")
        return MemorySnapshot(
            id=str(item_id) if item_id else None,
            text=str(text),
            type=str(memory_type),
            language=str(item_language) if item_language else None,
            metadata=metadata,
            source=source,
        )

    @staticmethod
    def _translate_error(exc: Exception) -> HindsightError:
        message = str(exc) or exc.__class__.__name__
        lowered = message.lower()
        if "401" in lowered or "unauthorized" in lowered or "api key" in lowered:
            return HindsightError(
                f"Hindsight authentication failed: {message}",
                code="hindsight_authentication_failed",
                status_code=401,
            )
        if "429" in lowered or "rate limit" in lowered:
            return HindsightError(
                f"Hindsight rate limit reached: {message}",
                code="hindsight_rate_limited",
                status_code=429,
            )
        return HindsightError(
            f"Hindsight operation failed: {message}",
            code="hindsight_connection_failed",
            status_code=503,
        )


hindsight_service = HindsightService()
