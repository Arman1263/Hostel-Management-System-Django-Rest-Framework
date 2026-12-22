# Architecture

## System overview

The application has a React/Vite browser client, a Django REST Framework API, and a relational database. The React UI uses JWT bearer tokens and currently calls authentication, profile, complaint, and account-creation endpoints.

## Runtime components

| Component | Responsibility |
|---|---|
| `frontend/` | Login, profile display, complaint UI, warden status actions, and admin account creation |
| `config/` | Django settings, WSGI/ASGI entry points, root routes |
| `accounts/` | Custom user model, user manager, profile and account views |
| `hostels/` | Hostel model, hostel CRUD, and warden assignment |
| `rooms/` | Room model, allocations, room CRUD, allocation and vacation actions |
| `complaints/` | Complaint model and role-scoped workflow |
| `common/` | Role constants and reusable permission classes |
| `meals/`, `announcements/` | Placeholder apps without registered API routes |

## Request flow

```mermaid
sequenceDiagram
    participant Browser
    participant React
    participant API as Django REST API
    participant Permissions
    participant Database

    Browser->>React: User action
    React->>API: HTTP JSON + Bearer access token
    API->>Permissions: Authenticate and authorize
    Permissions-->>API: Allow or deny
    API->>Database: ORM read/write
    Database-->>API: Data or constraint result
    API-->>React: JSON or validation error
```

## Data model

```mermaid
erDiagram
    USER ||--o| ROOM_ALLOCATION : has
    USER ||--o| WARDEN_HOSTEL : assigned
    HOSTEL ||--o| WARDEN_HOSTEL : assigned
    HOSTEL ||--o{ ROOM : contains
    ROOM ||--o{ ROOM_ALLOCATION : holds
    USER ||--o{ COMPLAINT : submits
    HOSTEL ||--o{ COMPLAINT : receives
    HOSTEL }o--|| USER : created_by

    USER {
        email string
        full_name string
        role string
        is_active boolean
        is_staff boolean
    }
    HOSTEL {
        name string
        address text
        capacity integer
        is_active boolean
    }
    WARDEN_HOSTEL {
        warden_id integer
        hostel_id integer
    }
    ROOM {
        hostel_id integer
        room_number string
        capacity integer
        is_active boolean
    }
    ROOM_ALLOCATION {
        student_id integer
        room_id integer
    }
    COMPLAINT {
        title string
        description text
        status string
        student_id integer
        hostel_id integer
    }
```

## Key constraints

- Email is the authentication username.
- Hostel names are unique.
- Warden/hostel assignments are both one-to-one.
- Room numbers are unique within a hostel.
- Hostel and room capacities must be greater than zero.
- A student has at most one room allocation.
- Complaints are ordered newest first.
- Complaint status values are `OPEN`, `IN_PROGRESS`, and `RESOLVED`.

## Frontend

`frontend/src/App.jsx` creates an Axios instance with `VITE_API_BASE_URL`, or `http://<hostname>:8000/api/` as fallback. It stores the access token in `localStorage`. Role checks control student complaint creation, warden status controls, and admin account creation.

## Configuration

Settings use `python-dotenv`. The default database engine is PostgreSQL unless `DB_ENGINE=sqlite`. Docker requires `SECRET_KEY` when `DJANGO_IN_DOCKER=1`. CORS and allowed hosts are environment-driven.

JWT access tokens last 60 minutes and refresh tokens last one day. Refresh rotation and blacklist-after-rotation are enabled.

## Deployment topology

Docker Compose runs PostgreSQL, Django/Gunicorn, and Nginx-served React on ports `8000` and `3000`. Render configuration runs only the Docker backend and managed PostgreSQL; it has no frontend web service.
