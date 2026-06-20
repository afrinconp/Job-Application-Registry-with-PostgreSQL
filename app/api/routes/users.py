from fastapi import APIRouter, Query
from app.api.deps import DbSession
from app.schemas import UserCreate, UserRead, UserUpdate
from app.services import UserService

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserRead, status_code=201)
def create_user(payload: UserCreate, db: DbSession):
    return UserService(db).create(payload)

@router.get("/", response_model=list[UserRead])
def list_users(db: DbSession, skip: int = 0, limit: int = Query(100, le=200)):
    return UserService(db).repo.list(skip, limit)

@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, db: DbSession):
    return UserService(db).get_or_404(user_id)

@router.put("/{user_id}", response_model=UserRead)
def update_user(user_id: int, payload: UserUpdate, db: DbSession):
    return UserService(db).update(user_id, payload)

@router.delete("/{user_id}")
def delete_user(user_id: int, db: DbSession, actor: str = "system"):
    return UserService(db).delete(user_id, actor)
