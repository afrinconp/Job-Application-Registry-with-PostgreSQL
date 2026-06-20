# Job Application Registry with PostgreSQL

A Dockerized Python application that replaces spreadsheet-based operational tracking with a centralized PostgreSQL registry. The selected domain is **job application tracking**, but the architecture can be adapted to customers, inventory, tickets, expenses, or other transactional records.

## Main Features

- FastAPI REST API with Swagger/OpenAPI documentation.
- PostgreSQL as the main persistence layer.
- Relational model with 6 tables: users, companies, job positions, applications, interviews, and audit logs.
- CRUD operations for all main entities.
- Search and filters for jobs and applications.
- Input validation using Pydantic.
- Soft delete to preserve traceability.
- Audit fields: `created_at`, `updated_at`, `created_by`, `updated_by`.
- Audit log table for create, update, and delete actions.
- Analytics endpoint with operational metrics.
- Multi-page browser interface at `/interface` to create, list, filter, update, delete, and analyze records through realistic user workflows.
- Alembic migrations.
- Seed data.
- Dockerfile and docker-compose setup.
- Tests with pytest.

## Technology Stack

| Component | Choice | Reason |
|---|---|---|
| API | FastAPI | Fast development, automatic docs, strong typing |
| Interface | HTML + CSS + JavaScript served by FastAPI | Simple UI with no extra frontend service required |
| Database | PostgreSQL | Required relational database and production-grade persistence |
| ORM | SQLAlchemy | Mature Python ORM with clear model definitions |
| Migrations | Alembic | Reproducible schema evolution |
| Validation | Pydantic | Strong request/response validation |
| Tests | pytest | Simple and widely used testing framework |
| Containers | Docker + Docker Compose | One-command reproducible execution |

## Architecture and Design Patterns

### 1. Repository Pattern

Implemented in `app/repositories/`.

Repositories isolate database queries from the rest of the application. This makes the services easier to test and prevents SQLAlchemy logic from spreading across API routes.

### 2. Service Layer

Implemented in `app/services/`.

Services contain business rules, such as duplicate prevention, foreign-key validation, audit registration, and soft delete behavior.

### 3. Dependency Injection

Implemented through FastAPI dependencies in `app/api/deps.py`.

The database session is injected into routes using `Depends(get_db)`, which keeps route handlers clean and makes testing easier.

### 4. Strategy-style Analytics Service

Implemented in `app/analytics/reporting.py`.

The analytics module centralizes metric calculations and can be extended with alternative reporting strategies.

## Data Model

### users

Stores internal users or simulated actors.

Important fields:

- `id`
- `name`
- `email`
- `role`
- audit fields

### companies

Stores companies offering positions.

Important fields:

- `id`
- `name`
- `industry`
- `country`
- audit fields

### job_positions

Stores jobs linked to companies.

Relationships:

- Many job positions belong to one company.

Important constraints:

- Unique combination of `company_id`, `title`, and `location`.

### applications

Stores job applications.

Relationships:

- One application belongs to one user.
- One application belongs to one job position.

Important constraints:

- Unique combination of `user_id` and `job_position_id` to prevent duplicate applications.

### interviews

Stores interviews linked to applications.

Relationships:

- Many interviews can belong to one application.

### audit_logs

Stores basic audit events.

Important fields:

- `table_name`
- `record_id`
- `action`
- `actor`
- `changed_at`

## Entity Relationship Summary

```text
users 1 --- N applications N --- 1 job_positions N --- 1 companies
applications 1 --- N interviews
audit_logs tracks changes across tables
```

## Requirements

- Docker
- Docker Compose

## Setup

Copy the environment example:

```bash
cp .env.example .env
```

Run the whole system:

```bash
docker compose up --build
```

The interactive web interface will be available at:

```text
http://localhost:8000/interface
```

The API root also opens the same interface:

```text
http://localhost:8000
```

Swagger documentation:

```text
http://localhost:8000/docs
```

Health check:

```bash
curl http://localhost:8000/health
```


## Web Interface

The project includes a multi-page browser interface served directly by FastAPI. After running:

```bash
docker compose up --build
```

Open:

```text
http://localhost:8000/interface
```

The interface is organized like a real internal registration system:

- **Dashboard**: operational metrics, application status summary, top companies, and recent applications.
- **Applications**: main transactional workflow to create, filter, edit, and soft delete applications. Users and jobs are selected from dropdowns instead of manually typing IDs.
- **Jobs & Companies**: master-data area to create companies first and then attach multiple job positions to them.
- **Users & Interviews**: supporting workflow to create simulated internal users and schedule interviews linked to existing applications.
- **Swagger API link**: direct access to `/docs` for technical validation.

The interface supports:

- Creating users, companies, job positions, applications, and interviews.
- Loading and inspecting records from PostgreSQL in tables.
- Filtering jobs by title, location, and company.
- Filtering applications by status, user, and source.
- Editing records using modal forms.
- Soft deleting records while preserving traceability.
- Viewing analytics metrics from the `/analytics/` endpoint.

The interface files are located in:

```text
app/ui/index.html
app/ui/applications.html
app/ui/jobs.html
app/ui/people.html
app/ui/common.js
app/ui/dashboard.js
app/ui/applications.js
app/ui/jobs.js
app/ui/people.js
app/ui/styles.css
```

This approach keeps the project simple and fully Dockerized with one backend container plus PostgreSQL, while still providing an intuitive interface for non-technical users.

## Useful Endpoints

### Users

```http
POST /users/
GET /users/
GET /users/{id}
PUT /users/{id}
DELETE /users/{id}
```

Example:

```bash
curl -X POST http://localhost:8000/users/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Andres Rincon","email":"andres@test.com","role":"admin","actor":"andres"}'
```

### Companies

```http
POST /companies/
GET /companies/
GET /companies/{id}
PUT /companies/{id}
DELETE /companies/{id}
```

Example:

```bash
curl -X POST http://localhost:8000/companies/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Open Data Corp","industry":"Technology","country":"Colombia","actor":"andres"}'
```

### Jobs

```http
POST /jobs/
GET /jobs/?title=Engineer&location=Remote
GET /jobs/{id}
PUT /jobs/{id}
DELETE /jobs/{id}
```

Example:

```bash
curl -X POST http://localhost:8000/jobs/ \
  -H "Content-Type: application/json" \
  -d '{"company_id":1,"title":"Backend Engineer","location":"Remote","salary_min":4000,"salary_max":7000,"actor":"andres"}'
```

### Applications

```http
POST /applications/
GET /applications/?status=submitted
GET /applications/{id}
PUT /applications/{id}
DELETE /applications/{id}
```

Example:

```bash
curl -X POST http://localhost:8000/applications/ \
  -H "Content-Type: application/json" \
  -d '{"user_id":1,"job_position_id":1,"status":"submitted","source":"LinkedIn","notes":"Applied today","actor":"andres"}'
```

### Interviews

```http
POST /interviews/
GET /interviews/
GET /interviews/{id}
PUT /interviews/{id}
DELETE /interviews/{id}
```

Example:

```bash
curl -X POST http://localhost:8000/interviews/ \
  -H "Content-Type: application/json" \
  -d '{"application_id":1,"scheduled_at":"2026-06-25T10:00:00Z","interview_type":"technical","result":"pending","actor":"andres"}'
```

## Analytics

Endpoint:

```http
GET /analytics/
```

Metrics included:

- Total applications.
- Total companies.
- Total jobs.
- Total interviews.
- Offer rate.
- Applications by status.
- Applications by source.
- Applications by month.
- Top companies by number of applications.

Example:

```bash
curl http://localhost:8000/analytics/
```

## Database Migrations

Migrations run automatically when the Docker container starts.

Manual command:

```bash
alembic upgrade head
```

## Seed Data

Seed data is loaded automatically on startup through:

```bash
python -m app.seed.seed_data
```

The seed process is idempotent: it skips loading when users already exist.

## Tests

Run tests locally:

```bash
pytest -q
```

Inside Docker:

```bash
docker compose run --rm api pytest -q
```

## Indexes and Constraints

Indexes were added for frequently filtered fields:

- `users.email`
- `companies.industry`
- `companies.country`
- `job_positions.company_id`
- `job_positions.title`
- `applications.status`
- `applications.user_id`
- `interviews.scheduled_at`

Constraints were added to avoid duplicates:

- Unique user email.
- Unique company name.
- Unique job per company, title, and location.
- Unique application per user and job position.

## Known Limitations

- Authentication is not implemented. The system uses a simulated `actor` field.
- Soft delete is implemented, but restore endpoints are not included.
- The included UI is intentionally lightweight and uses plain HTML/CSS/JavaScript instead of a full frontend framework.
- Tests are intentionally lightweight and should be expanded for production.

## Future Improvements

- Add JWT authentication and role-based permissions.
- Replace the lightweight UI with Streamlit, Dash, React, or another richer dashboard if needed.
- Add CSV export for analytics.
- Add CI pipeline with linting and tests.
- Add centralized structured logging.
- Add backup and restore commands for PostgreSQL.
- Add pagination metadata to list responses.

## Troubleshooting

### PostgreSQL enum already exists

If you previously ran an older version of the project and Docker kept the old PostgreSQL volume, reset the local containers and volumes:

```bash
docker compose down -v
docker compose up --build
```

The Alembic migration is idempotent for PostgreSQL enum types, but cleaning the volume is still recommended when testing a fresh submission from zero.
