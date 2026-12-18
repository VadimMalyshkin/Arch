"""HTTP-методы анализа подхода (UC-04)."""

from uuid import UUID

from fastapi import APIRouter, Depends

from formcheck_api.api.auth import get_current_user_id
from formcheck_api.api.dependencies import get_analysis_service
from formcheck_api.api.schemas import AnalysisCreated, StartAnalysisRequest
from formcheck_api.domain.access_policy import ensure_video_owner
from formcheck_api.services.analysis_service import AnalysisService, StartAnalysisCommand

router = APIRouter(prefix="/api/analyses", tags=["analyses"])


@router.post("", status_code=202, response_model=AnalysisCreated)
def start_analysis(
    body: StartAnalysisRequest,
    user_id: UUID = Depends(get_current_user_id),
    service: AnalysisService = Depends(get_analysis_service),
) -> AnalysisCreated:
    ensure_video_owner(user_id, body.video_key)
    analysis = service.start_analysis(StartAnalysisCommand(user_id=user_id, **body.model_dump()))
    return AnalysisCreated(
        analysis_id=analysis.id,
        status=analysis.status,
        compare_with_reference=analysis.compare_with_reference,
    )
