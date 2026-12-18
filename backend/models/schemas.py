from datetime import datetime
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from config import settings


ProgrammingLanguage = Literal["python", "javascript"]


class Severity(str, Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"


class FindingCategory(str, Enum):
    bug = "bug"
    security = "security"
    readability = "readability"
    performance = "performance"
    preference = "preference"


class MemoryMode(str, Enum):
    live = "live"
    disabled = "disabled"
    unavailable = "unavailable"
    bypassed = "bypassed"


class ReviewRequest(BaseModel):
    language: ProgrammingLanguage
    code: str = Field(min_length=1, max_length=settings.max_code_length)
    project_name: str = Field(default="MemoryCode Workspace", max_length=120)
    context: str | None = Field(default=None, max_length=2000)

    @field_validator("code")
    @classmethod
    def code_must_have_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Code cannot be empty")
        if "\x00" in value:
            raise ValueError("Code cannot contain null bytes")
        return value


class Finding(BaseModel):
    id: str
    title: str
    description: str
    severity: Severity
    category: FindingCategory
    confirmed: bool = False
    line: int | None = None
    suggestion: str


class MemorySnapshot(BaseModel):
    id: str | None = None
    text: str
    type: str = "unknown"
    language: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    source: Literal["recall", "reflect"] = "recall"


class ReviewResult(BaseModel):
    review_id: str
    language: ProgrammingLanguage
    project_name: str
    overall_assessment: str
    bugs: list[Finding]
    security_issues: list[Finding]
    readability_improvements: list[Finding]
    performance_improvements: list[Finding]
    personalized_recommendations: list[Finding]
    memories_used: list[MemorySnapshot]
    memory_mode: MemoryMode
    memory_error: str | None = None
    model: str
    created_at: datetime
    review_duration_ms: int


class FeedbackRequest(BaseModel):
    review_id: str
    suggestion_id: str
    decision: Literal["accepted", "rejected"]
    feedback: str = Field(min_length=3, max_length=2000)
    language: ProgrammingLanguage | None = None

    @field_validator("feedback")
    @classmethod
    def feedback_must_have_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Feedback cannot be empty")
        if "\x00" in value:
            raise ValueError("Feedback cannot contain null bytes")
        return value


class FeedbackResult(BaseModel):
    feedback_id: str
    review_id: str
    suggestion_id: str
    decision: Literal["accepted", "rejected"]
    retained: bool
    memory_id: str | None = None
    memory_mode: MemoryMode
    message: str


class PreferenceRequest(BaseModel):
    content: str = Field(min_length=3, max_length=2000)
    language: ProgrammingLanguage | None = None
    category: str = Field(default="team_standard", max_length=80)

    @field_validator("content")
    @classmethod
    def preference_must_have_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Preference cannot be empty")
        if "\x00" in value:
            raise ValueError("Preference cannot contain null bytes")
        return value


class PreferenceResult(BaseModel):
    retained: bool
    memory_mode: MemoryMode
    memory_id: str | None = None
    message: str


class MemoryListResponse(BaseModel):
    memories: list[MemorySnapshot]
    total: int | None = None
    memory_mode: MemoryMode
    message: str | None = None


class ReviewHistoryItem(BaseModel):
    review_id: str
    language: ProgrammingLanguage
    project_name: str
    overall_assessment: str
    finding_count: int
    memories_used_count: int
    memory_mode: MemoryMode
    created_at: datetime


class ReviewListResponse(BaseModel):
    reviews: list[ReviewHistoryItem]
    total: int


class StatsResponse(BaseModel):
    total_reviews: int
    stored_memories: int | None
    accepted_suggestions: int
    rejected_suggestions: int
    recent_reviews: list[ReviewHistoryItem]
    memory_mode: MemoryMode
    memory_error: str | None = None


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    service: str
    version: str
    groq_configured: bool
    hindsight_configured: bool
    hindsight_bank_id: str
    memory_mode: MemoryMode
    timestamp: datetime


class DemoCompareRequest(BaseModel):
    language: ProgrammingLanguage = "python"
    generic_code: str = Field(min_length=1, max_length=settings.max_code_length)
    personalized_code: str = Field(min_length=1, max_length=settings.max_code_length)
    preferences: str = Field(
        default=(
            "Our team prefers simple Python functions, meaningful variable names, "
            "minimal dependencies and clear error handling."
        ),
        min_length=3,
        max_length=4000,
    )
    project_name: str = Field(default="MemoryCode Demo", max_length=120)


class DemoComparison(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    id: str
    generic_review: ReviewResult
    personalized_review: ReviewResult
    memories_retrieved: list[MemorySnapshot]
    preferences: str
    explanation: str
    created_at: datetime


class ErrorResponse(BaseModel):
    detail: str
    code: str = "request_error"
