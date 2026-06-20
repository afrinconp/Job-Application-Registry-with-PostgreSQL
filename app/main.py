from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import users, companies, jobs, applications, interviews, analytics
from app.core.config import get_settings

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    description="Dockerized PostgreSQL data registration system for job applications.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory="app/ui"), name="static")

@app.get("/", include_in_schema=False)
def root_interface():
    return FileResponse("app/ui/index.html")

@app.get("/interface", include_in_schema=False)
def interface():
    return FileResponse("app/ui/index.html")

@app.get("/interface/applications", include_in_schema=False)
def applications_interface():
    return FileResponse("app/ui/applications.html")

@app.get("/interface/jobs", include_in_schema=False)
def jobs_interface():
    return FileResponse("app/ui/jobs.html")

@app.get("/interface/people", include_in_schema=False)
def people_interface():
    return FileResponse("app/ui/people.html")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "environment": settings.app_env}

app.include_router(users.router)
app.include_router(companies.router)
app.include_router(jobs.router)
app.include_router(applications.router)
app.include_router(interviews.router)
app.include_router(analytics.router)
