from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.entities import AuditAction
from app.repositories import UserRepository, CompanyRepository, JobRepository, ApplicationRepository, InterviewRepository, AuditRepository

class AuditService:
    def __init__(self, db: Session): self.repo = AuditRepository(db)
    def record(self, table_name, record_id, action, actor, details=None): self.repo.log(table_name, record_id, action, actor, details)

class CRUDService:
    table_name = ""
    def __init__(self, repo, audit: AuditService): self.repo, self.audit = repo, audit
    def get_or_404(self, item_id: int):
        obj = self.repo.get(item_id)
        if not obj: raise HTTPException(status_code=404, detail=f"{self.table_name} not found")
        return obj
    def delete(self, item_id: int, actor="system"):
        obj = self.get_or_404(item_id)
        self.repo.soft_delete(obj, actor)
        self.audit.record(self.table_name, item_id, AuditAction.delete, actor)
        return {"message": f"{self.table_name} deleted", "id": item_id}

class UserService(CRUDService):
    table_name = "users"
    def __init__(self, db: Session): super().__init__(UserRepository(db), AuditService(db))
    def create(self, payload):
        if self.repo.get_by_email(str(payload.email)):
            raise HTTPException(status_code=400, detail="A user with this email already exists")
        data = payload.model_dump(exclude={"actor"}); data.update(created_by=payload.actor, updated_by=payload.actor)
        obj = self.repo.create(data); self.audit.record(self.table_name, obj.id, AuditAction.create, payload.actor); return obj
    def update(self, item_id, payload):
        obj = self.get_or_404(item_id)
        if payload.email and self.repo.get_by_email(str(payload.email)) and str(payload.email) != obj.email:
            raise HTTPException(status_code=400, detail="A user with this email already exists")
        data = payload.model_dump(exclude_unset=True, exclude={"actor"}); data["updated_by"] = payload.actor
        obj = self.repo.update(obj, data); self.audit.record(self.table_name, obj.id, AuditAction.update, payload.actor); return obj

class CompanyService(CRUDService):
    table_name = "companies"
    def __init__(self, db: Session): super().__init__(CompanyRepository(db), AuditService(db))
    def create(self, payload):
        if self.repo.get_by_name(payload.name): raise HTTPException(status_code=400, detail="Company already exists")
        data = payload.model_dump(exclude={"actor"}); data.update(created_by=payload.actor, updated_by=payload.actor)
        obj = self.repo.create(data); self.audit.record(self.table_name, obj.id, AuditAction.create, payload.actor); return obj
    def update(self, item_id, payload):
        obj = self.get_or_404(item_id); data = payload.model_dump(exclude_unset=True, exclude={"actor"}); data["updated_by"] = payload.actor
        obj = self.repo.update(obj, data); self.audit.record(self.table_name, obj.id, AuditAction.update, payload.actor); return obj

class JobService(CRUDService):
    table_name = "job_positions"
    def __init__(self, db: Session):
        super().__init__(JobRepository(db), AuditService(db)); self.company_repo = CompanyRepository(db)
    def create(self, payload):
        if not self.company_repo.get(payload.company_id): raise HTTPException(status_code=404, detail="Company not found")
        data = payload.model_dump(exclude={"actor"}); data.update(created_by=payload.actor, updated_by=payload.actor)
        try: obj = self.repo.create(data)
        except IntegrityError: raise HTTPException(status_code=400, detail="Duplicated job for company, title and location")
        self.audit.record(self.table_name, obj.id, AuditAction.create, payload.actor); return obj
    def update(self, item_id, payload):
        obj = self.get_or_404(item_id)
        if payload.company_id and not self.company_repo.get(payload.company_id):
            raise HTTPException(status_code=404, detail="Company not found")
        data = payload.model_dump(exclude_unset=True, exclude={"actor"}); data["updated_by"] = payload.actor
        obj = self.repo.update(obj, data); self.audit.record(self.table_name, obj.id, AuditAction.update, payload.actor); return obj

class ApplicationService(CRUDService):
    table_name = "applications"
    def __init__(self, db: Session):
        super().__init__(ApplicationRepository(db), AuditService(db)); self.user_repo = UserRepository(db); self.job_repo = JobRepository(db)
    def create(self, payload):
        if not self.user_repo.get(payload.user_id): raise HTTPException(status_code=404, detail="User not found")
        if not self.job_repo.get(payload.job_position_id): raise HTTPException(status_code=404, detail="Job position not found")
        if self.repo.find_duplicate(payload.user_id, payload.job_position_id): raise HTTPException(status_code=400, detail="Application already exists")
        data = payload.model_dump(exclude={"actor"}); data.update(created_by=payload.actor, updated_by=payload.actor)
        obj = self.repo.create(data); self.audit.record(self.table_name, obj.id, AuditAction.create, payload.actor); return obj
    def update(self, item_id, payload):
        obj = self.get_or_404(item_id)
        if payload.user_id and not self.user_repo.get(payload.user_id):
            raise HTTPException(status_code=404, detail="User not found")
        if payload.job_position_id and not self.job_repo.get(payload.job_position_id):
            raise HTTPException(status_code=404, detail="Job position not found")
        new_user_id = payload.user_id or obj.user_id
        new_job_position_id = payload.job_position_id or obj.job_position_id
        duplicate = self.repo.find_duplicate(new_user_id, new_job_position_id)
        if duplicate and duplicate.id != obj.id:
            raise HTTPException(status_code=400, detail="Application already exists")
        data = payload.model_dump(exclude_unset=True, exclude={"actor"}); data["updated_by"] = payload.actor
        obj = self.repo.update(obj, data); self.audit.record(self.table_name, obj.id, AuditAction.update, payload.actor); return obj

class InterviewService(CRUDService):
    table_name = "interviews"
    def __init__(self, db: Session):
        super().__init__(InterviewRepository(db), AuditService(db)); self.app_repo = ApplicationRepository(db)
    def create(self, payload):
        if not self.app_repo.get(payload.application_id): raise HTTPException(status_code=404, detail="Application not found")
        data = payload.model_dump(exclude={"actor"}); data.update(created_by=payload.actor, updated_by=payload.actor)
        obj = self.repo.create(data); self.audit.record(self.table_name, obj.id, AuditAction.create, payload.actor); return obj
    def update(self, item_id, payload):
        obj = self.get_or_404(item_id); data = payload.model_dump(exclude_unset=True, exclude={"actor"}); data["updated_by"] = payload.actor
        obj = self.repo.update(obj, data); self.audit.record(self.table_name, obj.id, AuditAction.update, payload.actor); return obj
