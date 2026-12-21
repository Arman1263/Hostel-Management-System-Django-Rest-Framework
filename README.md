<div align="center">

# 🏨 Hostel Management System

### One dashboard for hostel operations

Role-based hostel management built with **Django REST Framework**, **React**, and **PostgreSQL**.

<p>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/Django-6.0-092E20?logo=django&logoColor=white" alt="Django 6" />
  <img src="https://img.shields.io/badge/DRF-3.16-red?logo=django&logoColor=white" alt="Django REST Framework" />
  <img src="https://img.shields.io/badge/React-19-149ECA?logo=react&logoColor=white" alt="React 19" />
  <img src="https://img.shields.io/badge/Database-PostgreSQL-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL" />
</p>

[Features](#-features) · [Screenshots](#-screenshots) · [Architecture](#-architecture) · [Run locally](RUN_LOCALLY.md) · [Docker Hub images](DEPLOYMENT.md) · [Tests](#-tests)

</div>

---

## ✨ Features

- **Role-based access:** separate Admin, Warden, and Student permissions, with JWT authentication.
- **Hostel and room management:** create hostels, assign wardens, manage rooms, and enforce room capacity.
- **Student allocations:** allocate and vacate rooms while checking availability and allocation rules.
- **Complaint workflow:** students submit and track complaints; wardens manage complaints for their assigned hostel.
- **Additional modules:** meals and announcements.
- **Responsive dashboard:** React interface for role-specific hostel operations.

| Role | Main capabilities |
|---|---|
| **Admin** | Manage accounts, hostels, wardens, rooms, and allocations |
| **Warden** | View assigned-hostel complaints and update their status |
| **Student** | View their own information and submit or track complaints |

## 📸 Screenshots

<p align="center">
  <img src="screenshots/admin_panel.png" width="32%" alt="Admin dashboard" />
  <img src="screenshots/warden_panel.png" width="32%" alt="Warden complaint dashboard" />
  <img src="screenshots/student_panel.png" width="32%" alt="Student dashboard" />
</p>

<p align="center"><sub>Admin · Warden · Student</sub></p>

## 🏗️ Architecture

```mermaid
flowchart LR
    Browser["User browser"]
    UI["React 19 + Vite<br/>Dashboard"]
    API["Django + DRF<br/>REST API"]
    Auth["JWT authentication<br/>Role-based permissions"]
    Data["PostgreSQL"]

    Browser --> UI
    UI -->|"JSON REST API + JWT"| API
    API --> Auth
    Auth --> Data
```

The frontend communicates with the API using JSON and JWT bearer tokens. Django applies role and ownership permissions before accessing application data.

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, Vite, Bootstrap, Axios |
| **Backend** | Python 3.12, Django 6, Django REST Framework, Simple JWT |
| **Data** | PostgreSQL for Docker; SQLite is available for local development |
| **Quality** | Pytest, pytest-django, pytest-cov |

## 🚀 Quick start

### Option A: Docker Compose (recommended)

Requirements: Docker Desktop (or Docker Engine) with the Compose plugin.

1. Clone the repository and enter its folder:

   ```bash
   git clone https://github.com/Arman1263/Hostel-Management-System-Django-Rest-Framework.git
   cd Hostel-Management-System-Django-Rest-Framework
   ```

2. Create your local environment file:

   ```bash
   cp .env.example .env
   ```

   On Windows PowerShell, use `Copy-Item .env.example .env`. Edit `.env` and replace `SECRET_KEY` and `POSTGRES_PASSWORD` with unique values. Set `SEED_ADMIN_PASSWORD` if you want to configure the demo admin password before startup.

3. Pull the published [backend image](https://hub.docker.com/r/armanshikalgar/hostel-backend) and [frontend image](https://hub.docker.com/r/armanshikalgar/hostel-frontend), then start the services:

   ```bash
   docker compose pull
   docker compose up --no-build -d
   ```

| Service | Local address |
|---|---|
| React dashboard | <http://localhost:3000> |
| Django API | <http://localhost:8000> |
| API health check | <http://localhost:8000/api/health/> |
| Django admin | <http://localhost:8000/admin/> |

Compose starts PostgreSQL, applies migrations, creates fake demo records, collects static files, and starts the API and dashboard. To inspect startup output and confirm the containers are running:

```bash
docker compose ps
docker compose logs -f backend
```

Press `Ctrl+C` to stop following the logs; the detached containers keep running. Verify the API at <http://localhost:8000/api/health/>; it should return `{"status":"ok"}`. In Windows PowerShell, you can check with `Invoke-RestMethod http://localhost:8000/api/health/`.

The seeded admin email is `admin@hostel.local`. Set `SEED_ADMIN_PASSWORD` in `.env`, or set a password after startup with `docker compose exec backend python manage.py changepassword admin@hostel.local`. Stop the services with `docker compose down`; this keeps the database volume. Use `docker compose down -v` only when you also want to delete that volume. **This is a fake-data-only demo; never use it with real student, hostel, or complaint data. Docker Hub distributes the images but does not run the application.**

### Option B: Run the backend and frontend separately

Requirements: Python 3.12 and Node.js 20 or newer.

1. Create and activate a Python virtual environment, then install backend dependencies:

   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

   Then install packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

2. Set up local settings and the database:

   ```bash
   cp .env.example .env
   ```

   On Windows PowerShell, use `Copy-Item .env.example .env`. The example configuration uses SQLite for local development.

   ```bash
   python manage.py migrate
   python manage.py seed_hostel_data
   python manage.py changepassword admin@hostel.local
   python manage.py runserver
   ```

3. In a second terminal, install frontend packages and start Vite:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

   Open the Vite URL printed in the terminal (normally <http://localhost:5173>). The API is available at <http://127.0.0.1:8000>.

The seed command creates local sample users and data without built-in passwords. Set optional `SEED_ADMIN_PASSWORD`, `SEED_WARDEN_PASSWORD`, or `SEED_STUDENT_PASSWORD` values in your untracked `.env`, or set passwords through Django Admin. Never reuse development credentials in a public deployment.

## 🔌 API overview

Most endpoints require `Authorization: Bearer <access-token>`.

| Purpose | Method and endpoint |
|---|---|
| Log in and obtain tokens | `POST /api/auth/login/` |
| Refresh an access token | `POST /api/auth/refresh/` |
| Log out / blacklist refresh token | `POST /api/auth/logout/` |
| Read the current user profile | `GET /api/auth/me/` |
| Manage hostels | `/api/hostels/` |
| Manage rooms and allocations | `/api/rooms/` |
| Manage complaints | `/api/complaints/` |

Endpoint access is restricted by role. Students can only access their own scoped records; wardens are limited to their assigned hostel where applicable.

## 🧪 Tests

Run the suite and coverage report:

```bash
python -m pip install -r requirements.txt
pytest
```

Local tests use SQLite. The PostgreSQL-only concurrency test verifies simultaneous allocation attempts for the last bed:

```bash
docker compose run --rm backend pytest
```

See [TESTING.md](TESTING.md) for coverage details and intentional exclusions.

## 🗂️ Repository layout

```text
accounts/       Custom user model, authentication, and roles
announcements/  Hostel announcements
complaints/     Complaint workflow
config/         Django settings and URL routing
frontend/       React + Vite dashboard
hostels/        Hostels and warden assignments
meals/          Meal management
rooms/          Rooms and student allocations
screenshots/    Dashboard images used above
tests/          Pytest API, RBAC, and workflow tests
```

## 🔒 Security note

This repository includes a development seed command and a Docker Compose setup intended for local evaluation. Before a public deployment, remove automatic production seeding, create the initial administrator through a secure one-time process, rotate any credentials already used, and configure strong environment secrets, allowed hosts, CORS origins, HTTPS, and database backups.

---

<div align="center">
  Built to make hostel operations clearer and easier.
</div>
