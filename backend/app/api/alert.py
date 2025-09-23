# This file defines the API routes for the user alert feature.
# All endpoints here are protected and require authentication.
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.features.user_alert.repository import user_alert_repository
from app.models import User, UserAlert
from app.schemas import UserAlertCreate, UserAlertRead

router = APIRouter()


@router.post("/", response_model=UserAlertRead, status_code=status.HTTP_201_CREATED)
async def create_alert(
    alert_in: UserAlertCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new alert for the currently authenticated user."""
    # The UserAlertCreate schema doesn't have user_id, so we add it here.
    db_alert = UserAlert(**alert_in.dict(), user_id=current_user.id)
    db.add(db_alert)
    await db.commit()
    await db.refresh(db_alert)
    return db_alert


@router.get("/me", response_model=list[UserAlertRead])
async def read_my_alerts(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve all alerts for the currently authenticated user."""
    # We need a method in the repository to fetch alerts by user_id.
    # For now, we can access the relationship directly from the user model.
    # A dedicated repository method would be a good future refinement.
    return current_user.alerts