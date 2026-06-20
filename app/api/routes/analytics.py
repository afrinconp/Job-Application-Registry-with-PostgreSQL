from fastapi import APIRouter
from app.api.deps import DbSession
from app.analytics.reporting import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/")
def analytics_report(db: DbSession):
    return AnalyticsService(db).full_report()
