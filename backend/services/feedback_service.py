from datetime import datetime, timezone
from uuid import uuid4

from models.schemas import (
    FeedbackRequest,
    FeedbackResult,
    MemoryMode,
    PreferenceRequest,
    PreferenceResult,
)
from services.errors import HindsightError, NotFoundError
from services.hindsight_service import hindsight_service
from services.storage_service import storage_service


class FeedbackService:
    def submit_feedback(self, request: FeedbackRequest) -> FeedbackResult:
        review = storage_service.get_review(request.review_id)
        if not review:
            raise NotFoundError(f"Review '{request.review_id}' was not found.")
        finding = self._find_finding(review, request.suggestion_id)
        if not finding:
            raise NotFoundError(
                f"Suggestion '{request.suggestion_id}' was not found in review '{request.review_id}'."
            )
        language = request.language or review.get("language") or "general"
        created_at = datetime.now(timezone.utc).isoformat()
        feedback_id = str(uuid4())
        memory_content = self._build_memory(request, finding, language)
        retained = False
        memory_id: str | None = None
        memory_mode = MemoryMode.disabled
        message = "Feedback was recorded, but Hindsight did not retain it."

        if not hindsight_service.configured:
            message = (
                "Feedback was recorded locally, but not retained in Hindsight because "
                "HINDSIGHT_API_KEY is not configured."
            )
        else:
            try:
                memory_id = hindsight_service.retain(
                    content=memory_content,
                    context=(
                        f"Code review feedback for {language}. Review {request.review_id}, "
                        f"suggestion {request.suggestion_id}."
                    ),
                    metadata={
                        "memory_type": "review_feedback",
                        "language": language,
                        "decision": request.decision,
                        "review_id": request.review_id,
                        "suggestion_id": request.suggestion_id,
                        "category": "accepted_preference" if request.decision == "accepted" else "rejected_context",
                    },
                )
                retained = True
                memory_mode = MemoryMode.live
                message = (
                    "Feedback was retained in Hindsight and is available to future reviews."
                    if request.decision == "accepted"
                    else "Rejection context was retained in Hindsight. It is not treated as a universal rule."
                )
            except HindsightError as exc:
                memory_mode = MemoryMode.unavailable
                message = f"Feedback was recorded locally, but Hindsight retain failed: {exc.message}"

        storage_service.save_feedback(
            {
                "feedback_id": feedback_id,
                "review_id": request.review_id,
                "suggestion_id": request.suggestion_id,
                "suggestion_title": finding.get("title", "Untitled finding"),
                "suggestion_description": finding.get("description", ""),
                "decision": request.decision,
                "feedback": request.feedback,
                "language": language,
                "created_at": created_at,
            }
        )
        return FeedbackResult(
            feedback_id=feedback_id,
            review_id=request.review_id,
            suggestion_id=request.suggestion_id,
            decision=request.decision,
            retained=retained,
            memory_id=memory_id,
            memory_mode=memory_mode,
            message=message,
        )

    @staticmethod
    def _find_finding(review: dict, suggestion_id: str) -> dict | None:
        categories = (
            "bugs",
            "security_issues",
            "readability_improvements",
            "performance_improvements",
            "personalized_recommendations",
        )
        for category in categories:
            for finding in review.get(category, []):
                if finding.get("id") == suggestion_id:
                    return finding
        return None

    @staticmethod
    def _build_memory(
        request: FeedbackRequest,
        finding: dict,
        language: str,
    ) -> str:
        if request.decision == "accepted":
            return (
                f"Team accepted a {language} code review suggestion. "
                f"Suggestion: {finding.get('title', '')}. "
                f"Details: {finding.get('description', '')}. "
                f"Team feedback: {request.feedback.strip()} "
                "Use this as positive evidence when the same pattern recurs."
            )
        return (
            f"Team rejected a {language} code review suggestion. "
            f"Suggestion: {finding.get('title', '')}. "
            f"Explanation: {request.feedback.strip()} "
            "This is review context, not a universal coding rule. Do not automatically recommend "
            "the same suggestion unless the user later confirms it as a preference."
        )


class PreferenceService:
    def retain_preference(self, request: PreferenceRequest) -> PreferenceResult:
        if not hindsight_service.configured:
            return PreferenceResult(
                retained=False,
                memory_mode=MemoryMode.disabled,
                message=(
                    "Preference was not retained because HINDSIGHT_API_KEY is not configured."
                ),
            )
        try:
            memory_id = hindsight_service.retain(
                content=(
                    f"Explicit team coding preference for {request.language or 'all languages'}: "
                    f"{request.content.strip()}"
                ),
                context="Explicit team standard or preference provided by a MemoryCode user.",
                metadata={
                    "memory_type": request.category,
                    "language": request.language or "all",
                    "category": request.category,
                },
            )
        except HindsightError as exc:
            return PreferenceResult(
                retained=False,
                memory_mode=MemoryMode.unavailable,
                message=f"Preference could not be retained in Hindsight: {exc.message}",
            )
        return PreferenceResult(
            retained=True,
            memory_mode=MemoryMode.live,
            memory_id=memory_id,
            message="Preference retained in Hindsight and available to future reviews.",
        )


feedback_service = FeedbackService()
preference_service = PreferenceService()
