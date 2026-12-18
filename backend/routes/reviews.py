from fastapi import APIRouter, Query, status

from models.schemas import (
    FeedbackRequest,
    FeedbackResult,
    PreferenceRequest,
    PreferenceResult,
    ReviewRequest,
    ReviewResult,
)
from services.feedback_service import feedback_service, preference_service
from services.review_service import review_service

router = APIRouter()


@router.post("/review", response_model=ReviewResult, status_code=status.HTTP_201_CREATED)
def create_review(request: ReviewRequest) -> ReviewResult:
    return review_service.review_code(
        code=request.code,
        language=request.language,
        project_name=request.project_name,
        context=request.context,
    )


@router.post("/feedback", response_model=FeedbackResult, status_code=status.HTTP_201_CREATED)
def submit_feedback(request: FeedbackRequest) -> FeedbackResult:
    return feedback_service.submit_feedback(request)


@router.post("/preferences", response_model=PreferenceResult, status_code=status.HTTP_201_CREATED)
def retain_preference(request: PreferenceRequest) -> PreferenceResult:
    return preference_service.retain_preference(request)
