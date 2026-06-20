from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator
from app.models.entities import ApplicationStatus, InterviewType, UserRole


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    role: UserRole = UserRole.analyst
    actor: str = "system"

class UserUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    actor: str = "system"

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: EmailStr
    role: UserRole
    created_at: datetime
    updated_at: datetime

class CompanyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    industry: str = Field(min_length=2, max_length=120)
    country: str = Field(min_length=2, max_length=100)
    actor: str = "system"

class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=160)
    industry: Optional[str] = Field(default=None, min_length=2, max_length=120)
    country: Optional[str] = Field(default=None, min_length=2, max_length=100)
    actor: str = "system"

class CompanyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    industry: str
    country: str
    created_at: datetime
    updated_at: datetime

class JobCreate(BaseModel):
    company_id: int
    title: str = Field(min_length=2, max_length=160)
    location: str = Field(min_length=2, max_length=120)
    salary_min: Optional[float] = Field(default=None, ge=0)
    salary_max: Optional[float] = Field(default=None, ge=0)
    actor: str = "system"

    @model_validator(mode="after")
    def check_salary_range(self):
        if self.salary_min is not None and self.salary_max is not None and self.salary_min > self.salary_max:
            raise ValueError("salary_min cannot be greater than salary_max")
        return self

class JobUpdate(BaseModel):
    company_id: Optional[int] = None
    title: Optional[str] = Field(default=None, min_length=2, max_length=160)
    location: Optional[str] = Field(default=None, min_length=2, max_length=120)
    salary_min: Optional[float] = Field(default=None, ge=0)
    salary_max: Optional[float] = Field(default=None, ge=0)
    actor: str = "system"

class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    title: str
    location: str
    salary_min: Optional[float]
    salary_max: Optional[float]
    created_at: datetime
    updated_at: datetime

class ApplicationCreate(BaseModel):
    user_id: int
    job_position_id: int
    status: ApplicationStatus = ApplicationStatus.draft
    source: str = Field(default="manual", min_length=2, max_length=120)
    notes: Optional[str] = None
    actor: str = "system"

class ApplicationUpdate(BaseModel):
    user_id: Optional[int] = None
    job_position_id: Optional[int] = None
    status: Optional[ApplicationStatus] = None
    source: Optional[str] = Field(default=None, min_length=2, max_length=120)
    notes: Optional[str] = None
    actor: str = "system"

class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    job_position_id: int
    status: ApplicationStatus
    source: str
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

class InterviewCreate(BaseModel):
    application_id: int
    scheduled_at: datetime
    interview_type: InterviewType
    result: Optional[str] = None
    actor: str = "system"

class InterviewUpdate(BaseModel):
    scheduled_at: Optional[datetime] = None
    interview_type: Optional[InterviewType] = None
    result: Optional[str] = None
    actor: str = "system"

class InterviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_id: int
    scheduled_at: datetime
    interview_type: InterviewType
    result: Optional[str]
    created_at: datetime
    updated_at: datetime
