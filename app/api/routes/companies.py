from fastapi import APIRouter, Query
from app.api.deps import DbSession
from app.schemas import CompanyCreate, CompanyRead, CompanyUpdate
from app.services import CompanyService

router = APIRouter(prefix="/companies", tags=["companies"])

@router.post("/", response_model=CompanyRead, status_code=201)
def create_company(payload: CompanyCreate, db: DbSession):
    return CompanyService(db).create(payload)

@router.get("/", response_model=list[CompanyRead])
def list_companies(db: DbSession, skip: int = 0, limit: int = Query(100, le=200)):
    return CompanyService(db).repo.list(skip, limit)

@router.get("/{company_id}", response_model=CompanyRead)
def get_company(company_id: int, db: DbSession):
    return CompanyService(db).get_or_404(company_id)

@router.put("/{company_id}", response_model=CompanyRead)
def update_company(company_id: int, payload: CompanyUpdate, db: DbSession):
    return CompanyService(db).update(company_id, payload)

@router.delete("/{company_id}")
def delete_company(company_id: int, db: DbSession, actor: str = "system"):
    return CompanyService(db).delete(company_id, actor)
