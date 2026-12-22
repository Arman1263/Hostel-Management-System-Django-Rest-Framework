# Hostel Management System

A role-based hostel operations API and React dashboard built with Django REST Framework, React, Vite, and PostgreSQL. The implemented UI primarily manages JWT login, complaints, and admin account creation; hostel, room, and allocation operations are available through the REST API.

## Features

- JWT login, refresh, logout/refresh-token blacklist, and current-profile endpoints.
- Three application roles: `ADMIN`, `WARDEN`, and `STUDENT`.
- Admin-only hostel CRUD and warden assignment.
- Admin and assigned-warden room CRUD, room allocation, and deallocation.
- Complaint creation by room-allocated students, role-scoped complaint viewing, and admin/warden status updates.
- React dashboard for login, complaint submission/viewing, warden status updates, and admin account creation.
- PostgreSQL for Compose and Render; SQLite is supported for local development.

## Technology stack

| Area | Technology |
|---|---|
| Backend | Python 3.12, Django 6.0.1, Django REST Framework 3.16.1 |
| Authentication | Simple JWT, bearer access tokens, refresh-token blacklist |
| Database | PostgreSQL 16; SQLite for local/test use |
| Frontend | React 19, Vite 7, Axios, Bootstrap 5 |
| Production | Gunicorn, WhiteNoise, Nginx |
| Containers | Docker and Docker Compose |
| Tests | Pytest, pytest-django, pytest-cov |

## Architecture

```mermaid
flowchart LR
    Browser --> React["React + Vite dashboard"]
    React -->|Bearer JWT / JSON| DRF["Django REST Framework"]
    DRF --> Auth["JWT and role permissions"]
    Auth --> Models["Django models"]
    Models --> Database["PostgreSQL or SQLite"]
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Roles

| Role | Implemented capabilities |
|---|---|
| `ADMIN` | Create students and wardens, manage all hostels, assign wardens, manage rooms and allocations, view all complaints, update/delete complaints |
| `WARDEN` | Manage rooms only in the assigned hostel, allocate/vacate students in that hostel, view complaints in that hostel, update/delete complaints |
| `STUDENT` | Read the own profile, create complaints only after room allocation, and view only own complaints |

Full matrix: [docs/ROLES_AND_PERMISSIONS.md](docs/ROLES_AND_PERMISSIONS.md).

## Screenshots

<!-- Screenshot placeholder: Admin dashboard -->
<!-- Screenshot placeholder: Warden dashboard -->
<!-- Screenshot placeholder: Student dashboard -->

The repository also contains `screenshots/admin_panel.png`, `screenshots/warden_panel.png`, and `screenshots/student_panel.png`.

## Quick start

Requirements: Docker Engine/Desktop with the Compose plugin.

```bash
cp .env.example .env
# Set a strong SECRET_KEY and POSTGRES_PASSWORD in .env.
docker compose up --build
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
# Set a strong SECRET_KEY and POSTGRES_PASSWORD in .env.
docker compose up --build
```

| Service | Address |
|---|---|
| React dashboard | `http://localhost:3000` |
| Django API | `http://localhost:8000` |
| Health check | `http://localhost:8000/api/health/` |
| Django admin | `http://localhost:8000/admin/` |

Compose runs migrations, seed data, and static collection before Gunicorn starts. Seed passwords are optional; without them, seeded accounts receive unusable passwords.

Details: [docs/SETUP.md](docs/SETUP.md).

## API overview

All API routes are under `/api/`.

| Method | Endpoint | Access |
|---|---|---|
| `POST` | `/api/auth/login/` | Public |
| `POST` | `/api/auth/refresh/` | Public |
| `POST` | `/api/auth/logout/` | Refresh token in body |
| `GET` | `/api/auth/me/` | Authenticated |
| `GET` | `/api/auth/admin-test/` | Admin |
| `POST` | `/api/auth/create-student/` | Admin |
| `POST` | `/api/auth/create-warden/` | Admin |
| `GET/POST` | `/api/hostels/` | Admin |
| `GET/PATCH/PUT/DELETE` | `/api/hostels/{id}/` | Admin |
| `POST` | `/api/hostels/assign-warden/` | Admin |
| `GET/POST` | `/api/rooms/` | Admin or assigned warden |
| `GET/PATCH/PUT/DELETE` | `/api/rooms/{id}/` | Admin or assigned warden |
| `POST` | `/api/rooms/allocate/` | Admin or assigned warden |
| `POST` | `/api/rooms/vacate/{student_id}/` | Admin or assigned warden |
| `GET/POST` | `/api/complaints/` | Authenticated/list; student/create |
| `GET/PATCH/PUT/DELETE` | `/api/complaints/{id}/` | Scoped read; admin/warden update/delete |

Details: [docs/API.md](docs/API.md).

## Testing

The suite is configured for local SQLite use:

```powershell
$env:DB_ENGINE='sqlite'
python -m pytest -q
```

Verified in this worktree: `115 passed, 1 skipped`. The frontend production build and Django system check also passed. See [docs/TESTING.md](docs/TESTING.md).

## Deployment

- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- [render.yaml](render.yaml) describes Render and PostgreSQL.
- Docker Compose is for local development and demonstration, not a production baseline.

## Docker Hub references

Repository text refers to `armanshikalgar/hostel-backend:1.0` and `armanshikalgar/hostel-frontend:1.0`. Compose and Render do not use these names, and their availability/currentness was not verified.

## Project structure

```text
accounts/       custom user model, JWT profile and account views
hostels/        hostels and warden-hostel assignments
rooms/          rooms and student-room allocations
complaints/     complaint workflow
common/         shared roles and permission classes
config/         Django settings and root URL configuration
frontend/       React/Vite dashboard
tests/          pytest API and RBAC tests
docs/           maintained project documentation
screenshots/    existing dashboard screenshots
```

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [API](docs/API.md)
- [Roles and permissions](docs/ROLES_AND_PERMISSIONS.md)
- [Setup](docs/SETUP.md)
- [Testing](docs/TESTING.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Contributing](CONTRIBUTING.md)
- [Documentation notes](DOCS_NOTES.md)

## Security

Never commit `.env`, database credentials, seed passwords, access tokens, or `test_data.txt`. Use unique secrets and HTTPS in public deployments. Public demo seeding is not suitable for real student or hostel data.
