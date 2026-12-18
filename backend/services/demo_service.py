from datetime import datetime, timezone
from uuid import uuid4

from models.schemas import DemoCompareRequest, DemoComparison
from services.hindsight_service import hindsight_service
from services.review_service import review_service
from services.storage_service import storage_service


class DemoService:
    def compare(self, request: DemoCompareRequest) -> DemoComparison:
        generic_review = review_service.review_code(
            code=request.generic_code,
            language=request.language,
            project_name=f"{request.project_name} · Generic",
            context="Generic baseline review without team memory.",
            include_memory=False,
        )
        hindsight_service.retain(
            content=(
                f"Explicit team coding preference for {request.language}: {request.preferences.strip()}"
            ),
            context="MemoryCode before-and-after demonstration team preference.",
            metadata={
                "memory_type": "team_standard",
                "language": request.language,
                "category": "demo_preference",
            },
        )
        personalized_review = review_service.review_code(
            code=request.personalized_code,
            language=request.language,
            project_name=f"{request.project_name} · Personalized",
            context="Personalized review using remembered team standards.",
            include_memory=True,
        )
        explanation = self._build_explanation(generic_review, personalized_review)
        comparison = DemoComparison(
            id=str(uuid4()),
            generic_review=generic_review,
            personalized_review=personalized_review,
            memories_retrieved=personalized_review.memories_used,
            preferences=request.preferences,
            explanation=explanation,
            created_at=datetime.now(timezone.utc),
        )
        stored = comparison.model_dump(mode="json")
        storage_service.save_demo(stored)
        return comparison

    @staticmethod
    def _build_explanation(generic_review, personalized_review) -> str:
        generic_count = (
            len(generic_review.bugs)
            + len(generic_review.security_issues)
            + len(generic_review.readability_improvements)
            + len(generic_review.performance_improvements)
        )
        personalized_count = (
            len(personalized_review.bugs)
            + len(personalized_review.security_issues)
            + len(personalized_review.readability_improvements)
            + len(personalized_review.performance_improvements)
            + len(personalized_review.personalized_recommendations)
        )
        memory_count = len(personalized_review.memories_used)
        return (
            f"The generic review was generated without team memories and returned {generic_count} "
            f"findings. The personalized review recalled {memory_count} Hindsight memories and "
            f"returned {personalized_count} findings, including team-specific recommendations. "
            "The comparison reflects live Hindsight retain and recall operations, not a simulated response."
        )

    def latest(self) -> DemoComparison | None:
        stored = storage_service.get_latest_demo()
        return DemoComparison.model_validate(stored) if stored else None


demo_service = DemoService()
