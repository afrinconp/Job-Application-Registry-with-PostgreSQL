from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.entities import Application, Company, JobPosition, User, Interview

class AnalyticsService:
    """Strategy-style analytics service for operational metrics."""
    def __init__(self, db: Session):
        self.db = db

    def summary(self) -> dict:
        total_applications = self.db.query(func.count(Application.id)).filter(Application.is_deleted == False).scalar() or 0
        total_companies = self.db.query(func.count(Company.id)).filter(Company.is_deleted == False).scalar() or 0
        total_jobs = self.db.query(func.count(JobPosition.id)).filter(JobPosition.is_deleted == False).scalar() or 0
        total_interviews = self.db.query(func.count(Interview.id)).filter(Interview.is_deleted == False).scalar() or 0
        offered = self.db.query(func.count(Application.id)).filter(Application.status == "offered", Application.is_deleted == False).scalar() or 0
        return {
            "total_applications": total_applications,
            "total_companies": total_companies,
            "total_jobs": total_jobs,
            "total_interviews": total_interviews,
            "offer_rate": round(offered / total_applications, 4) if total_applications else 0,
        }

    def applications_by_status(self) -> list[dict]:
        rows = self.db.query(Application.status, func.count(Application.id)).filter(Application.is_deleted == False).group_by(Application.status).all()
        return [{"status": str(status.value if hasattr(status, "value") else status), "count": count} for status, count in rows]

    def applications_by_source(self) -> list[dict]:
        rows = self.db.query(Application.source, func.count(Application.id)).filter(Application.is_deleted == False).group_by(Application.source).order_by(func.count(Application.id).desc()).all()
        return [{"source": source, "count": count} for source, count in rows]

    def applications_by_month(self) -> list[dict]:
        month = func.to_char(Application.created_at, "YYYY-MM")
        rows = self.db.query(month.label("month"), func.count(Application.id)).filter(Application.is_deleted == False).group_by(month).order_by(month).all()
        return [{"month": m, "count": c} for m, c in rows]

    def top_companies(self, limit: int = 5) -> list[dict]:
        rows = (
            self.db.query(Company.name, func.count(Application.id).label("applications"))
            .join(JobPosition, JobPosition.company_id == Company.id)
            .join(Application, Application.job_position_id == JobPosition.id)
            .filter(Application.is_deleted == False)
            .group_by(Company.name)
            .order_by(func.count(Application.id).desc())
            .limit(limit)
            .all()
        )
        return [{"company": name, "applications": count} for name, count in rows]

    def full_report(self) -> dict:
        return {
            "summary": self.summary(),
            "applications_by_status": self.applications_by_status(),
            "applications_by_source": self.applications_by_source(),
            "applications_by_month": self.applications_by_month(),
            "top_companies": self.top_companies(),
        }
