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
| Python 3.12, Django 6, Django REST Framework | React 19, Vite, Bootstrap, Axios | SQLite for local development, Simple JWT |

## 🚀 Run it locally

This project can run locally without Docker. Follow the [Windows setup guide](RUN_LOCALLY.md) for environment setup, migrations, and commands to start both servers.

| Service | Local URL |
|---|---|
| React dashboard | [http://localhost:5173](http://localhost:5173) |
| Django API | [http://127.0.0.1:8000](http://127.0.0.1:8000) |
| Django Admin | [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) |

Create an admin account locally with `python manage.py createsuperuser`. Demo credentials and local database files are intentionally not included in this repository.

## 🔌 API at a glance

| Purpose | Endpoint |
|---|---|
| Log in and obtain JWT tokens | `POST /api/auth/login/` |
| Refresh a JWT | `POST /api/auth/refresh/` |
| Get the signed-in user | `GET /api/auth/me/` |
| Manage hostels | `/api/hostels/` |
| Manage rooms | `/api/rooms/` |
| Allocate a student to a room | `POST /api/rooms/allocate/` |
| Manage complaints | `/api/complaints/` |

Most endpoints require authentication. Permissions depend on the user's role and, for wardens, their assigned hostel.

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
