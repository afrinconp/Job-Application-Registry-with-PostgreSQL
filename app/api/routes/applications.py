from fastapi import APIRouter, Query
from app.api.deps import DbSession
from app.models.entities import ApplicationStatus
from app.schemas import ApplicationCreate, ApplicationRead, ApplicationUpdate
from app.services import ApplicationService

router = APIRouter(prefix="/applications", tags=["applications"])

@router.post("/", response_model=ApplicationRead, status_code=201)
def create_application(payload: ApplicationCreate, db: DbSession):
    return ApplicationService(db).create(payload)

@router.get("/", response_model=list[ApplicationRead])
def list_applications(db: DbSession, status: ApplicationStatus | None = None, source: str | None = None, user_id: int | None = None, skip: int = 0, limit: int = Query(100, le=200)):
    return ApplicationService(db).repo.search(status, source, user_id, skip, limit)

@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(application_id: int, db: DbSession):
    return ApplicationService(db).get_or_404(application_id)

@router.put("/{application_id}", response_model=ApplicationRead)
def update_application(application_id: int, payload: ApplicationUpdate, db: DbSession):
    return ApplicationService(db).update(application_id, payload)

@router.delete("/{application_id}")
def delete_application(application_id: int, db: DbSession, actor: str = "system"):
    return ApplicationService(db).delete(application_id, actor)
