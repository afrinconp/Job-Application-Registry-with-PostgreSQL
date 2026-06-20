from fastapi import APIRouter, Query
from app.api.deps import DbSession
from app.schemas import InterviewCreate, InterviewRead, InterviewUpdate
from app.services import InterviewService

router = APIRouter(prefix="/interviews", tags=["interviews"])

@router.post("/", response_model=InterviewRead, status_code=201)
def create_interview(payload: InterviewCreate, db: DbSession):
    return InterviewService(db).create(payload)

@router.get("/", response_model=list[InterviewRead])
def list_interviews(db: DbSession, skip: int = 0, limit: int = Query(100, le=200)):
    return InterviewService(db).repo.list(skip, limit)

@router.get("/{interview_id}", response_model=InterviewRead)
def get_interview(interview_id: int, db: DbSession):
    return InterviewService(db).get_or_404(interview_id)

@router.put("/{interview_id}", response_model=InterviewRead)
def update_interview(interview_id: int, payload: InterviewUpdate, db: DbSession):
    return InterviewService(db).update(interview_id, payload)

@router.delete("/{interview_id}")
def delete_interview(interview_id: int, db: DbSession, actor: str = "system"):
    return InterviewService(db).delete(interview_id, actor)
