import pytest
from pydantic import ValidationError
from app.schemas import JobCreate, UserCreate


def test_user_email_validation():
    with pytest.raises(ValidationError):
        UserCreate(name="Test User", email="invalid-email")


def test_salary_range_validation():
    with pytest.raises(ValidationError):
        JobCreate(company_id=1, title="Engineer", location="Remote", salary_min=9000, salary_max=1000)
