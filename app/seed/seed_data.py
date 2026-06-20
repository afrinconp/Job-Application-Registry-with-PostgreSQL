from datetime import datetime, timedelta, timezone
from sqlalchemy.exc import IntegrityError
from app.db.session import SessionLocal
from app.models.entities import Application, ApplicationStatus, Company, Interview, InterviewType, JobPosition, User, UserRole


def run_seed():
    db = SessionLocal()
    try:
        if db.query(User).count() > 0:
            print("Seed skipped: data already exists")
            return

        users = [
            User(name="Andres Rincon", email="andres@example.com", role=UserRole.admin, created_by="seed", updated_by="seed"),
            User(name="Maria Analyst", email="maria@example.com", role=UserRole.analyst, created_by="seed", updated_by="seed"),
            User(name="Carlos Recruiter", email="carlos@example.com", role=UserRole.recruiter, created_by="seed", updated_by="seed"),
        ]
        db.add_all(users)

        companies = [
            Company(name="DataNova", industry="Technology", country="Colombia", created_by="seed", updated_by="seed"),
            Company(name="HealthOps", industry="Healthcare", country="Mexico", created_by="seed", updated_by="seed"),
            Company(name="FinCloud", industry="Fintech", country="USA", created_by="seed", updated_by="seed"),
            Company(name="RetailMind", industry="Retail", country="Spain", created_by="seed", updated_by="seed"),
        ]
        db.add_all(companies)
        db.commit()

        jobs = [
            JobPosition(company_id=companies[0].id, title="Backend Engineer", location="Remote", salary_min=4000, salary_max=7000, created_by="seed", updated_by="seed"),
            JobPosition(company_id=companies[0].id, title="Data Engineer", location="Bogota", salary_min=3500, salary_max=6500, created_by="seed", updated_by="seed"),
            JobPosition(company_id=companies[1].id, title="ML Engineer", location="Remote", salary_min=4500, salary_max=8000, created_by="seed", updated_by="seed"),
            JobPosition(company_id=companies[2].id, title="AI Automation Engineer", location="Remote", salary_min=5000, salary_max=9000, created_by="seed", updated_by="seed"),
            JobPosition(company_id=companies[3].id, title="Python Developer", location="Madrid", salary_min=3000, salary_max=5500, created_by="seed", updated_by="seed"),
        ]
        db.add_all(jobs)
        db.commit()

        statuses = [ApplicationStatus.submitted, ApplicationStatus.interviewing, ApplicationStatus.rejected, ApplicationStatus.offered, ApplicationStatus.draft]
        sources = ["LinkedIn", "Referral", "Company Website", "Recruiter", "Manual"]
        applications = []
        for idx, job in enumerate(jobs):
            app = Application(
                user_id=users[idx % len(users)].id,
                job_position_id=job.id,
                status=statuses[idx],
                source=sources[idx],
                notes=f"Seeded application for {job.title}",
                created_at=datetime.now(timezone.utc) - timedelta(days=idx * 7),
                created_by="seed",
                updated_by="seed",
            )
            applications.append(app)
        db.add_all(applications)
        db.commit()

        interviews = [
            Interview(application_id=applications[1].id, scheduled_at=datetime.now(timezone.utc) + timedelta(days=2), interview_type=InterviewType.technical, result="pending", created_by="seed", updated_by="seed"),
            Interview(application_id=applications[3].id, scheduled_at=datetime.now(timezone.utc) - timedelta(days=4), interview_type=InterviewType.final, result="offer", created_by="seed", updated_by="seed"),
        ]
        db.add_all(interviews)
        db.commit()
        print("Seed completed")
    except IntegrityError:
        db.rollback()
        print("Seed skipped because data already exists")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
