# API reference

Base path: `/api/`. Protected endpoints require `Authorization: Bearer <access-token>`.

## Pagination

List endpoints use page-number pagination:

```json
{"count": 1, "next": null, "previous": null, "results": []}
```

## Authentication

### `POST /api/auth/login/`

Public. Accepts `{"email":"...","password":"..."}`. Returns `200` with `access` and `refresh`.

### `POST /api/auth/refresh/`

Accepts `{"refresh":"<refresh token>"}`. Returns new access and refresh tokens.

### `POST /api/auth/logout/`

Accepts `{"refresh":"<refresh token>"}`. Blacklists it and returns `200`.

### `GET /api/auth/me/`

Authenticated. Returns email, role, and `has_room_allocation`.

### `GET /api/auth/admin-test/`

Admin only. Returns `{"message":"Hello Admin"}`.

### `POST /api/auth/create-student/`

Admin only.

```json
{"email":"student@example.com","full_name":"Student Name","password":"minimum-8-characters"}
```

The saved role is forcibly `STUDENT`; the `role` field is not exposed.

### `POST /api/auth/create-warden/`

Admin only. Same payload and validation. The saved role is forcibly `WARDEN`.

## Health

### `GET /api/health/`

Public. Returns `{"status":"ok"}`.

## Hostels

### `GET /api/hostels/`

Admin only; stable primary-key ordering.

### `POST /api/hostels/`

Admin only.

```json
{"name":"North Residence","address":"1 Campus Road","capacity":40,"is_active":true}
```

Capacity must be greater than zero. `created_by` comes from the authenticated admin.

### `GET /api/hostels/{id}/`

Admin only.

### `PATCH /api/hostels/{id}/`

Admin only; partial update.

### `PUT /api/hostels/{id}/`

Admin only; full update.

### `DELETE /api/hostels/{id}/`

Admin only.

### `POST /api/hostels/assign-warden/`

Admin only.

```json
{"warden":1,"hostel":2}
```

The user must be `WARDEN`. The warden and hostel assignments are one-to-one.

## Rooms

### `GET /api/rooms/`

Admin or warden. Admin sees all rooms. A warden sees rooms in the assigned hostel. `?hostel=<id>` is an additional filter. A warden without assignment receives no rooms.

### `POST /api/rooms/`

Admin or assigned warden.

```json
{"hostel":2,"room_number":"101","capacity":2,"is_active":true}
```

Room number must be unique per hostel and capacity must be positive.

### `GET /api/rooms/{id}/`

Admin or assigned warden.

### `PATCH /api/rooms/{id}/`

Admin or assigned warden. Warden updates are restricted to the assigned hostel.

### `PUT /api/rooms/{id}/`

Admin or assigned warden. Warden updates are restricted to the assigned hostel.

### `DELETE /api/rooms/{id}/`

Admin or assigned warden.

### `POST /api/rooms/allocate/`

Admin or assigned warden.

```json
{"student":3,"room":4}
```

The student must be `STUDENT`, must not already have an allocation, and the room must have capacity. A warden must allocate in the assigned hostel.

### `POST /api/rooms/vacate/{student_id}/`

Admin or assigned warden. Deletes the student's allocation. Returns `400` when no allocation exists. Warden scope applies.

## Complaints

### `GET /api/complaints/`

- Admin: all complaints.
- Warden: assigned-hostel complaints.
- Student: only own complaints.
- Warden without assignment: none.

### `POST /api/complaints/`

Student only.

```json
{"title":"Broken window","description":"The window latch is broken."}
```

The student must have a room allocation. Hostel and student are derived server-side.

### `GET /api/complaints/{id}/`

Role scoped.

### `PATCH /api/complaints/{id}/`

Admin or assigned warden.

```json
{"status":"IN_PROGRESS"}
```

Valid statuses: `OPEN`, `IN_PROGRESS`, `RESOLVED`.

### `PUT /api/complaints/{id}/`

Admin or assigned warden. Title, description, student, hostel, and timestamps are read-only in the status serializer.

### `DELETE /api/complaints/{id}/`

Admin or assigned warden.

## Django Admin

`/admin/` provides the built-in Django admin interface.
