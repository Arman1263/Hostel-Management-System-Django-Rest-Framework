# Roles and permissions

## Roles

| Role | Value |
|---|---|
| Admin | `ADMIN` |
| Warden | `WARDEN` |
| Student | `STUDENT` |

The default role is `STUDENT`.

## Permission classes

| Permission | Requirement |
|---|---|
| `IsAuthenticated` | Valid JWT access token |
| `IsAdmin` | Authenticated and `role=ADMIN` |
| `IsWarden` | Authenticated and `role=WARDEN` |
| `IsStudent` | Authenticated and `role=STUDENT` |
| `IsAdminOrWarden` | Authenticated and role is `ADMIN` or `WARDEN` |

Missing or invalid authentication is `401`; authenticated lack of permission is `403`.

## Endpoint matrix

| Endpoint/action | Admin | Warden | Student | Anonymous |
|---|---|---|---|---|
| Login, refresh, health | Allowed | Allowed | Allowed | Allowed |
| Logout | Allowed | Allowed | Allowed | Valid refresh token |
| Profile | Allowed | Allowed | Allowed | 401 |
| Admin test | 200 | 403 | 403 | 401 |
| Create student/warden | 201 | 403 | 403 | 401 |
| Hostel CRUD | Allowed | 403 | 403 | 401 |
| Assign warden | Allowed | 403 | 403 | 401 |
| Room list/detail/create/update/delete | All rooms | Assigned hostel only | 403 | 401 |
| Allocate/vacate | Allowed | Assigned hostel only | 403 | 401 |
| Complaint list/detail | All | Assigned hostel | Own only | 401 |
| Create complaint | 403 | 403 | Room-allocated student | 401 |
| Update complaint status | Allowed | Assigned hostel | 403 | 401 |
| Delete complaint | Allowed | Assigned hostel | 403 | 401 |

## Warden boundary

`WardenHostel` is a one-to-one relation.

- Room operations are scoped to the assigned hostel.
- Allocation and vacation are rechecked for the assigned hostel.
- Complaint list/detail and status/delete operations are scoped to the assigned hostel.
- A warden with no assignment cannot manage rooms or complaints.

## Student boundary

- Complaint creation requires role `STUDENT` and an existing `RoomAllocation`.
- Complaint list/detail is restricted to own complaints.
- Students cannot update status or delete complaints.

## Admin boundary

- Hostels can only be managed by admins.
- Admins bypass warden assignment scoping for backend operations.
- The React UI exposes account creation but not hostel, room, or allocation management.
