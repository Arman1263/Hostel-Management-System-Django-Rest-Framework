# Setup

## Requirements

### Docker Compose

- Docker Engine/Desktop
- Docker Compose plugin

### Local processes

- Python 3.12
- Node.js 20 or newer
- PostgreSQL optional; SQLite is the local example

## Environment variables

Copy `.env.example` to `.env` and replace development placeholders.

| Variable | Purpose | Default/example |
|---|---|---|
| `SECRET_KEY` | Django signing key; required in Docker | `.env.example` placeholder |
| `DEBUG` | Django debug mode | `False` |
| `ALLOWED_HOSTS` | Comma-separated hosts | `localhost,127.0.0.1,backend` |
| `CORS_ALLOWED_ORIGINS` | Comma-separated browser origins | Localhost ports |
| `CSRF_TRUSTED_ORIGINS` | Trusted HTTPS origins | Empty |
| `DB_ENGINE` | `sqlite` or PostgreSQL mode | `sqlite` in example |
| `POSTGRES_DB` | PostgreSQL database name | `hostel_management` |
| `POSTGRES_USER` | PostgreSQL username | `hostel` |
| `POSTGRES_PASSWORD` | PostgreSQL password | Compose development fallback |
| `POSTGRES_HOST` | PostgreSQL host | `db` |
| `POSTGRES_PORT` | PostgreSQL port | `5432` |
| `SEED_ADMIN_EMAIL` | Seed/admin email | `admin@hostel.local` |
| `SEED_ADMIN_PASSWORD` | Optional seed admin password | Empty |
| `SEED_WARDEN_PASSWORD` | Optional seed warden password | Empty |
| `SEED_STUDENT_PASSWORD` | Optional seed student password | Empty |
| `VITE_API_BASE_URL` | Frontend API base URL | Hostname-derived fallback |

Security settings include `SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS`, `SECURE_HSTS_INCLUDE_SUBDOMAINS`, `SECURE_HSTS_PRELOAD`, `SESSION_COOKIE_SECURE`, and `CSRF_COOKIE_SECURE`.

## Docker Compose

PowerShell:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

The backend command runs migrations, `seed_hostel_data`, static collection, and Gunicorn. PostgreSQL data persists in `postgres_data`.

Stop:

```bash
docker compose down
```

Remove containers and database volume:

```bash
docker compose down -v
```

## Separate local processes

Create a Python 3.12 environment:

```bash
py -3.12 -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Activate on macOS/Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Set SQLite and initialize:

```powershell
$env:DB_ENGINE='sqlite'
python manage.py migrate
python manage.py seed_hostel_data
python manage.py runserver
```

Frontend terminal:

```bash
cd frontend
npm install
npm run dev
```

The Vite terminal displays the frontend URL, normally `http://localhost:5173`.

## Seeded data

`seed_hostel_data` creates:

- Admin at `SEED_ADMIN_EMAIL`, default `admin@hostel.local`.
- Warden `warden@hostel.local`.
- Student `student@hostel.local`.
- Hostel `North Residence`.
- Room `101`, capacity `2`.
- Student room allocation.

Without seed passwords, newly created users receive unusable passwords. Set password variables before seeding or set passwords through Django Admin/`changepassword`.
