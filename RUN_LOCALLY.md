# Run Locally (No Docker)

## Requirements

- Python 3.12
- Node.js and npm

Run the backend and frontend in separate PowerShell terminals from the project folder.

## 1. Set up the backend

Create and activate a virtual environment, then install the Python dependencies:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Copy the example configuration, then set local development options:

```powershell
Copy-Item .env.example .env
```

In `.env`, set `DB_ENGINE=sqlite` and `DEBUG=True`. Replace the placeholder secret key with a random local-only value.

Apply database migrations and create an admin login:

```powershell
python manage.py migrate
python manage.py createsuperuser
```

Start Django:

```powershell
python manage.py runserver
```

The backend runs at <http://127.0.0.1:8000/> and Django Admin at <http://127.0.0.1:8000/admin/>.

## 2. Set up the frontend

In a second PowerShell terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the frontend at <http://localhost:5173/>. It connects to the backend on port `8000` by default.

The project uses the local `db.sqlite3` database, created when you run migrations. Stop either server with `Ctrl+C`.
