# Hostel Management System

A role-based hostel management application with a Django REST Framework API and a React dashboard.

## Features

- Email-based accounts with Admin, Warden, and Student roles
- JWT login and role-based API permissions
- Hostel and warden assignments
- Room management, capacity checks, and student room allocation
- Student complaint submission and warden complaint status updates
- Admin tools for managing users and hostel records

## Dashboard Screenshots

### Admin

![Admin dashboard](screenshots/admin_panel.png)

### Student

![Student dashboard](screenshots/student_panel.png)

### Warden

![Warden dashboard](screenshots/warden_panel.png)

## Tech Stack

- **Backend:** Python, Django, Django REST Framework, Simple JWT
- **Frontend:** React, Vite, Bootstrap, Axios
- **Development database:** SQLite

## Run Locally

See [RUN_LOCALLY.md](RUN_LOCALLY.md) for Windows setup instructions, environment configuration, migrations, and commands to start the backend and frontend without Docker.

The local API is served at `http://127.0.0.1:8000/` and the frontend at `http://localhost:5173/`.

## Main API Endpoints

| Purpose | Endpoint |
|---|---|
| Obtain JWT tokens | `POST /api/auth/login/` |
| Refresh JWT tokens | `POST /api/auth/refresh/` |
| Current account | `GET /api/auth/me/` |
| Hostels | `/api/hostels/` |
| Rooms | `/api/rooms/` |
| Allocate a student to a room | `POST /api/rooms/allocate/` |
| Complaints | `/api/complaints/` |

Most API endpoints require authentication. Admin and warden permissions vary by operation.
