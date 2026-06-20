from sqlalchemy.orm import Session
from app.models.entities import Application, AuditLog, Company, JobPosition, User, Interview
from app.repositories.base import BaseRepository

class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session): super().__init__(db, User)
    def get_by_email(self, email: str): return self.db.query(User).filter(User.email == email, User.is_deleted == False).first()

class CompanyRepository(BaseRepository[Company]):
    def __init__(self, db: Session): super().__init__(db, Company)
    def get_by_name(self, name: str): return self.db.query(Company).filter(Company.name == name, Company.is_deleted == False).first()

class JobRepository(BaseRepository[JobPosition]):
    def __init__(self, db: Session): super().__init__(db, JobPosition)
    def search(self, company_id=None, title=None, location=None, skip=0, limit=100):
        q = self.db.query(JobPosition).filter(JobPosition.is_deleted == False)
        if company_id: q = q.filter(JobPosition.company_id == company_id)
        if title: q = q.filter(JobPosition.title.ilike(f"%{title}%"))
        if location: q = q.filter(JobPosition.location.ilike(f"%{location}%"))
        return q.offset(skip).limit(limit).all()

class ApplicationRepository(BaseRepository[Application]):
    def __init__(self, db: Session): super().__init__(db, Application)
    def find_duplicate(self, user_id: int, job_position_id: int):
        return self.db.query(Application).filter(Application.user_id == user_id, Application.job_position_id == job_position_id, Application.is_deleted == False).first()
    def search(self, status=None, source=None, user_id=None, skip=0, limit=100):
        q = self.db.query(Application).filter(Application.is_deleted == False)
        if status: q = q.filter(Application.status == status)
        if source: q = q.filter(Application.source.ilike(f"%{source}%"))
        if user_id: q = q.filter(Application.user_id == user_id)
        return q.offset(skip).limit(limit).all()

class InterviewRepository(BaseRepository[Interview]):
    def __init__(self, db: Session): super().__init__(db, Interview)

class AuditRepository:
    def __init__(self, db: Session): self.db = db
    def log(self, table_name: str, record_id: int, action, actor: str, details: str | None = None):
        log = AuditLog(table_name=table_name, record_id=record_id, action=action, actor=actor, details=details)
        self.db.add(log)
        self.db.commit()
        return log
