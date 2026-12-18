from fastapi import APIRouter, Query

from models.schemas import (
    MemoryListResponse,
    MemoryMode,
    ReviewHistoryItem,
    ReviewListResponse,
    StatsResponse,
)
from services.errors import HindsightError
from services.hindsight_service import hindsight_service
from services.storage_service import storage_service

router = APIRouter()


@router.get("/memories", response_model=MemoryListResponse)
def list_memories(
    query: str | None = Query(default=None, max_length=1000),
    language: str | None = Query(default=None, max_length=40),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> MemoryListResponse:
    if not hindsight_service.configured:
        return MemoryListResponse(
            memories=[],
            total=None,
            memory_mode=hindsight_service.mode,
            message=(
                "HINDSIGHT_API_KEY is not configured. No live Hindsight memories are available."
            ),
        )
    try:
        memories, total = hindsight_service.list_memories(
            limit=limit,
            offset=offset,
            query=query,
            language=language,
        )
        return MemoryListResponse(
            memories=memories,
            total=total,
            memory_mode=hindsight_service.mode,
        )
    except HindsightError as exc:
        return MemoryListResponse(
            memories=[],
            total=None,
            memory_mode=MemoryMode.unavailable,
            message=exc.message,
        )


@router.get("/reviews", response_model=ReviewListResponse)
def list_reviews(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> ReviewListResponse:
    reviews, total = storage_service.list_reviews(limit=limit, offset=offset)
    return ReviewListResponse(
        reviews=[_to_history_item(review) for review in reviews],
        total=total,
    )


@router.get("/stats", response_model=StatsResponse)
def get_stats() -> StatsResponse:
    reviews, total_reviews = storage_service.list_reviews(limit=5, offset=0)
    accepted, rejected = storage_service.feedback_counts()
    stored_memories: int | None = None
    memory_error: str | None = None
    memory_mode = hindsight_service.mode
    if hindsight_service.configured:
        try:
            _, stored_memories = hindsight_service.list_memories(limit=1, offset=0)
            memory_mode = hindsight_service.mode
        except HindsightError as exc:
            memory_mode = MemoryMode.unavailable
            memory_error = exc.message
    else:
        memory_error = "HINDSIGHT_API_KEY is not configured."
    return StatsResponse(
        total_reviews=total_reviews,
        stored_memories=stored_memories,
        accepted_suggestions=accepted,
        rejected_suggestions=rejected,
        recent_reviews=[_to_history_item(review) for review in reviews],
        memory_mode=memory_mode,
        memory_error=memory_error,
    )


def _to_history_item(review: dict) -> ReviewHistoryItem:
    finding_count = sum(
        len(review.get(category, []))
        for category in (
            "bugs",
            "security_issues",
            "readability_improvements",
            "performance_improvements",
            "personalized_recommendations",
        )
    )
    return ReviewHistoryItem(
        review_id=review.get("review_id", ""),
        language=review.get("language", "python"),
        project_name=review.get("project_name", "MemoryCode Workspace"),
        overall_assessment=review.get("overall_assessment", ""),
        finding_count=finding_count,
        memories_used_count=len(review.get("memories_used", [])),
        memory_mode=review.get("memory_mode", "disabled"),
        created_at=review.get("created_at"),
    )
