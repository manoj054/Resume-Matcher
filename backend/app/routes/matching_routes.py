"""AI resume matching API routes."""

from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.controllers import matching_controller
from app.models.user_model import User
from app.schemas.match_schema import DashboardStatsResponse, MatchRequest, MatchResultResponse, QuickMatchRequest
from app.utils.jwt_handler import get_current_user

router = APIRouter(prefix="/api/matching", tags=["AI Matching"])


@router.get("/dashboard", response_model=DashboardStatsResponse)
def dashboard_stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> DashboardStatsResponse:
    return matching_controller.handle_dashboard_stats(db, user)


@router.post("/analyze", response_model=MatchResultResponse, status_code=status.HTTP_201_CREATED)
def analyze_match(payload: MatchRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> MatchResultResponse:
    return matching_controller.handle_run_match(db, user, payload)


@router.post("/quick-analyze", response_model=MatchResultResponse, status_code=status.HTTP_201_CREATED)
def quick_analyze_match(payload: QuickMatchRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> MatchResultResponse:
    return matching_controller.handle_quick_match(db, user, payload)


@router.get("/results", response_model=List[MatchResultResponse])
def list_results(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> List[MatchResultResponse]:
    return matching_controller.handle_list_matches(db, user)


@router.delete("/results/{match_id}")
def delete_result(match_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict:
    return matching_controller.handle_delete_match(db, user, match_id)
