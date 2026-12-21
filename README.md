<div align="center">

# 🏨 Hostel Management System

### A smarter way to manage hostel operations

Role-based hostel management powered by **Django REST Framework** and **React**.

<p>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/Django-6.0-092E20?logo=django&logoColor=white" alt="Django 6" />
  <img src="https://img.shields.io/badge/DRF-3.16-red?logo=django&logoColor=white" alt="Django REST Framework" />
  <img src="https://img.shields.io/badge/React-19-149ECA?logo=react&logoColor=white" alt="React 19" />
</p>

<p>
  <a href="#screenshots">Explore the dashboard</a> ·
  <a href="RUN_LOCALLY.md">Run locally</a> ·
  <a href="#api-at-a-glance">API overview</a>
</p>

</div>

---

## ✨ What you can do

- **Manage accounts by role** — Admin, Warden, and Student accounts with JWT authentication.
- **Organize hostels and rooms** — Create hostels, assign wardens, and manage room capacity.
- **Allocate students** — Assign students to rooms while checking capacity and hostel permissions.
- **Handle complaints** — Students submit complaints; wardens track and update their status.
- **Work through a dashboard** — A React interface for signing in and completing key complaint workflows.

## 👥 Role overview

| Role | Main responsibilities |
|---|---|
| **Admin** | Manage accounts, hostels, wardens, rooms, and room allocations |
| **Warden** | View complaints for the assigned hostel and update complaint status |
| **Student** | Submit complaints after being allocated to a room and view their complaints |

## 📸 Screenshots

<p align="center">
  <img src="screenshots/admin_panel.png" width="32%" alt="Admin dashboard showing complaint and account management" />
  <img src="screenshots/student_panel.png" width="32%" alt="Student dashboard showing the complaint form and complaint history" />
  <img src="screenshots/warden_panel.png" width="32%" alt="Warden dashboard showing hostel complaints and status actions" />
</p>

<p align="center">
  <sub>Admin · Student · Warden</sub>
</p>

## 🧰 Built with

| Backend | Frontend | Data & authentication |
|---|---|---|
| Python 3.12, Django 6, Django REST Framework | React 19, Vite, Bootstrap, Axios | PostgreSQL in Docker, SQLite fallback, Simple JWT |

## 🚀 Run from a fresh clone

### Docker (recommended)

1. Copy `.env.example` to `.env`, then set a strong `SECRET_KEY` and `POSTGRES_PASSWORD`. Never commit `.env`.

2. Start PostgreSQL, Django, and React:

```bash
docker compose up --build
```

| Service | URL |
|---|---|
| React dashboard | <http://localhost:3000> |
| Django API | <http://localhost:8000> |
| Health check | <http://localhost:8000/api/health/> |
| Django admin | <http://localhost:8000/admin/> |

The backend waits for PostgreSQL, applies migrations, and seeds sample data automatically.

Stop and remove containers plus the database volume:

```bash
docker compose down -v
```

### Local Python

Use Python 3.12:

```bash
python -m venv arman
arman\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_hostel_data
python manage.py runserver
```

Set `DB_ENGINE=sqlite` in `.env` for local development. Docker uses PostgreSQL.

## 🔐 Seeded accounts

| Role | Email | Password |
|---|---|---|
| Admin | `admin@hostel.local` | `AdminPass123!` |
| Warden | `warden@hostel.local` | `WardenPass123!` |
| Student | `student@hostel.local` | `StudentPass123!` |

The seed command is idempotent:

```bash
python manage.py seed_hostel_data
```

## 🔌 Postman-ready API examples

Most endpoints require `Authorization: Bearer <access-token>`.

| Role | Method and endpoint | Example JSON body |
|---|---|---|
| Any | `POST /api/auth/login/` | `{"email":"student@hostel.local","password":"StudentPass123!"}` |
| Any | `POST /api/auth/refresh/` | `{"refresh":"<refresh-token>"}` |
| Any | `POST /api/auth/logout/` | `{"refresh":"<refresh-token>"}` |
| Authenticated | `GET /api/auth/me/` | No body |
| Admin | `POST /api/auth/create-student/` | `{"email":"new.student@example.com","full_name":"New Student","password":"StudentPass123!"}` |
| Admin | `POST /api/auth/create-warden/` | `{"email":"new.warden@example.com","full_name":"New Warden","password":"WardenPass123!"}` |
| Admin | `POST /api/hostels/` | `{"name":"South Residence","address":"2 Campus Road","capacity":40,"is_active":true}` |
| Admin | `POST /api/hostels/assign-warden/` | `{"warden":2,"hostel":1}` |
| Admin or assigned warden | `GET /api/rooms/` | No body |
| Admin or assigned warden | `POST /api/rooms/` | `{"hostel":1,"room_number":"102","capacity":2,"is_active":true}` |
| Admin or assigned warden | `POST /api/rooms/allocate/` | `{"student":3,"room":1}` |
| Admin or assigned warden | `POST /api/rooms/vacate/<student-id>/` | No body |
| Student | `POST /api/complaints/` | `{"title":"Leaking tap","description":"The bathroom tap is leaking."}` |
| Student | `GET /api/complaints/` | No body; only owned complaints |
| Warden | `GET /api/complaints/` | No body; only assigned-hostel complaints |
| Warden or admin | `PATCH /api/complaints/<id>/` | `{"status":"IN_PROGRESS"}` |
| Warden or admin | `DELETE /api/complaints/<id>/` | No body |

Accepted complaint statuses are `OPEN`, `IN_PROGRESS`, and `RESOLVED`.

## Running tests

Install dependencies with `python -m pip install -r requirements.txt`, then run the test suite and coverage report with:

```bash
pytest
```

By default, local tests use a temporary SQLite test database. To run against PostgreSQL using the Compose service:

```bash
docker compose run --rm backend pytest
```

The PostgreSQL run includes the row-locking concurrency test; it is skipped on SQLite because SQLite does not provide `select_for_update` row locks.

## 🗂️ Project layout

```text
accounts/       Custom user model, authentication, and roles
hostels/        Hostels and warden assignments
rooms/          Rooms and student allocations
complaints/     Complaint workflow
config/         Django project settings and routes
frontend/       React + Vite dashboard
screenshots/    Dashboard images used in this README
```

---

<div align="center">
  Built for clearer, simpler hostel operations.
</div>
