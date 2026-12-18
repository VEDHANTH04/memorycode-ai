import time
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from models.schemas import (
    Finding,
    FindingCategory,
    MemoryMode,
    MemorySnapshot,
    ProgrammingLanguage,
    ReviewResult,
    Severity,
)
from services.ai_service import ai_service
from services.errors import AIServiceError, HindsightError
from services.hindsight_service import hindsight_service
from services.storage_service import storage_service


class ReviewService:
    def review_code(
        self,
        code: str,
        language: ProgrammingLanguage,
        project_name: str = "MemoryCode Workspace",
        context: str | None = None,
        include_memory: bool = True,
    ) -> ReviewResult:
        started = time.perf_counter()
        memories: list[MemorySnapshot] = []
        reflection: str | None = None
        memory_mode = MemoryMode.bypassed
        memory_error: str | None = None

        if include_memory:
            if not hindsight_service.configured:
                memory_mode = MemoryMode.disabled
                memory_error = (
                    "HINDSIGHT_API_KEY is not configured. This review used general standards only."
                )
            else:
                query = self._build_recall_query(code, language)
                try:
                    memories = hindsight_service.recall(
                        query=query,
                        language=language,
                        limit=12,
                    )
                    memory_mode = MemoryMode.live
                    if memories and settings_reflect_enabled():
                        try:
                            reflection = hindsight_service.reflect(
                                query=(
                                    "Which remembered team standards should be applied to this code "
                                    "review, and why?"
                                ),
                                context=(
                                    f"Reviewing {language} code. Recalled memories:\n"
                                    + "\n".join(memory.text for memory in memories[:8])
                                ),
                            )
                        except HindsightError as exc:
                            memory_error = f"Recall succeeded, but reflection failed: {exc.message}"
                except HindsightError as exc:
                    memory_mode = MemoryMode.unavailable
                    memory_error = exc.message

        ai_payload = ai_service.review_code(
            code=code,
            language=language,
            memories=[memory.model_dump() for memory in memories],
            reflection=reflection,
            context=context,
        )
        result = self._build_result(
            ai_payload=ai_payload,
            code=code,
            language=language,
            project_name=project_name,
            memories=memories,
            memory_mode=memory_mode,
            memory_error=memory_error,
            started=started,
        )
        stored = result.model_dump(mode="json")
        stored["code"] = code
        storage_service.save_review(stored)
        return result

    @staticmethod
    def _build_recall_query(code: str, language: ProgrammingLanguage) -> str:
        compact_code = " ".join(code.strip().split())[:1800]
        return (
            f"Team coding standards, preferences, previous review feedback, accepted suggestions, "
            f"rejected suggestion context, and recurring mistakes relevant to this {language} review.\n"
            f"Code context: {compact_code}"
        )

    @staticmethod
    def _build_result(
        ai_payload: dict[str, Any],
        code: str,
        language: ProgrammingLanguage,
        project_name: str,
        memories: list[MemorySnapshot],
        memory_mode: MemoryMode,
        memory_error: str | None,
        started: float,
    ) -> ReviewResult:
        assessment = str(ai_payload.get("overall_assessment") or "").strip()
        if not assessment:
            raise AIServiceError(
                "Groq response did not include an overall assessment.",
                code="ai_malformed_response",
                status_code=502,
            )
        return ReviewResult(
            review_id=str(uuid4()),
            language=language,
            project_name=project_name,
            overall_assessment=assessment,
            bugs=ReviewService._normalize_findings(ai_payload.get("bugs"), FindingCategory.bug),
            security_issues=ReviewService._normalize_findings(
                ai_payload.get("security_issues"), FindingCategory.security
            ),
            readability_improvements=ReviewService._normalize_findings(
                ai_payload.get("readability_improvements"), FindingCategory.readability
            ),
            performance_improvements=ReviewService._normalize_findings(
                ai_payload.get("performance_improvements"), FindingCategory.performance
            ),
            personalized_recommendations=ReviewService._normalize_findings(
                ai_payload.get("personalized_recommendations"), FindingCategory.preference
            ),
            memories_used=memories,
            memory_mode=memory_mode,
            memory_error=memory_error,
            model=ai_service.model,
            created_at=datetime.now(timezone.utc),
            review_duration_ms=int((time.perf_counter() - started) * 1000),
        )

    @staticmethod
    def _normalize_findings(value: Any, category: FindingCategory) -> list[Finding]:
        if not isinstance(value, list):
            return []
        findings: list[Finding] = []
        for index, item in enumerate(value, start=1):
            if not isinstance(item, dict):
                continue
            title = str(item.get("title") or "Untitled finding").strip()
            description = str(item.get("description") or "").strip()
            suggestion = str(item.get("suggestion") or "").strip()
            if not description and not suggestion:
                continue
            raw_severity = str(item.get("severity") or "medium").lower()
            severity = raw_severity if raw_severity in Severity.__members__ else Severity.medium
            raw_category = str(item.get("category") or category.value).lower()
            item_category = (
                raw_category if raw_category in FindingCategory.__members__ else category.value
            )
            raw_line = item.get("line")
            line = raw_line if isinstance(raw_line, int) and raw_line > 0 else None
            findings.append(
                Finding(
                    id=str(item.get("id") or f"{category.value}-{index}"),
                    title=title,
                    description=description,
                    severity=Severity(severity),
                    category=FindingCategory(item_category),
                    confirmed=bool(item.get("confirmed")) if category == FindingCategory.bug else False,
                    line=line,
                    suggestion=suggestion,
                )
            )
        return findings


def settings_reflect_enabled() -> bool:
    from config import settings

    return settings.enable_hindsight_reflect


review_service = ReviewService()
