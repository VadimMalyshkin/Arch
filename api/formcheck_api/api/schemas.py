"""Тела запросов и ответов API."""

from uuid import UUID

from pydantic import BaseModel, Field

from formcheck_api.domain.analysis import AnalysisStatus


class StartAnalysisRequest(BaseModel):
    exercise_id: int = Field(gt=0)
    video_key: str = Field(min_length=1, max_length=512)
    duration_s: float = Field(gt=0)
    width_px: int = Field(gt=0)
    height_px: int = Field(gt=0)


class AnalysisCreated(BaseModel):
    analysis_id: UUID
    status: AnalysisStatus
    compare_with_reference: bool
