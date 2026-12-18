from fastapi import APIRouter, status

from models.schemas import DemoCompareRequest, DemoComparison
from services.demo_service import demo_service

router = APIRouter()


@router.post("/demo/compare", response_model=DemoComparison, status_code=status.HTTP_201_CREATED)
def run_demo_comparison(request: DemoCompareRequest) -> DemoComparison:
    return demo_service.compare(request)


@router.get("/demo/compare", response_model=DemoComparison)
def get_latest_demo_comparison() -> DemoComparison:
    comparison = demo_service.latest()
    if not comparison:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404,
            detail="No demo comparison has been run. Submit POST /demo/compare first.",
        )
    return comparison
