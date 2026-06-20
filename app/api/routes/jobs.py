from fastapi import APIRouter, Query
from app.api.deps import DbSession
from app.schemas import JobCreate, JobRead, JobUpdate
from app.services import JobService

router = APIRouter(prefix="/jobs", tags=["jobs"])

@router.post("/", response_model=JobRead, status_code=201)
def create_job(payload: JobCreate, db: DbSession):
    return JobService(db).create(payload)

@router.get("/", response_model=list[JobRead])
def list_jobs(db: DbSession, company_id: int | None = None, title: str | None = None, location: str | None = None, skip: int = 0, limit: int = Query(100, le=200)):
    return JobService(db).repo.search(company_id, title, location, skip, limit)

@router.get("/{job_id}", response_model=JobRead)
def get_job(job_id: int, db: DbSession):
    return JobService(db).get_or_404(job_id)

@router.put("/{job_id}", response_model=JobRead)
def update_job(job_id: int, payload: JobUpdate, db: DbSession):
    return JobService(db).update(job_id, payload)

@router.delete("/{job_id}")
def delete_job(job_id: int, db: DbSession, actor: str = "system"):
    return JobService(db).delete(job_id, actor)
