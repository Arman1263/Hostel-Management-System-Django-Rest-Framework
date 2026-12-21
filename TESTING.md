# Test suite

Run `pytest` to execute the tests and report coverage for the accounts, hostels, rooms, complaints, common, and config packages.

Latest run: **114 passed, 1 skipped, 76% total package coverage** on local SQLite. The only skipped test is the PostgreSQL row-locking concurrency check. The Compose/PostgreSQL run completed with **115 passed** and exercised that concurrency case.

## Covered

- JWT login, bad credentials, refresh rotation, blacklisted refresh tokens, expired/invalid access tokens, and anonymous access.
- Role permissions for account creation, admin-only endpoints, hostel CRUD, room CRUD, warden assignment, room allocation/vacating, and complaint operations.
- Per-user complaint list and detail scoping, warden hostel scoping, and attempts to modify another student's complaint.
- Account creation validation, positive hostel/room capacities, duplicate room numbers, occupied-room capacity, duplicate active student allocation, and bed reuse after vacating.
- Model/database capacity constraints, seed command idempotency, and concurrent allocation of a room's final bed on PostgreSQL.

Tests use independent database fixtures; no test relies on another test's state or order.

## Not covered

- There are no payment or fee models/endpoints in this repository.
- `meals` and `announcements` currently contain placeholder models/views and have no registered API routes.
- The API exposes student account creation but no user list/retrieve/update/delete endpoints, and it exposes no allocation list/detail endpoint. Those unsupported operations are intentionally not tested.
- Browser UI behavior, production email delivery, external infrastructure, and PostgreSQL-specific concurrency are not covered by local SQLite runs. Run `docker compose run --rm backend pytest` to exercise the concurrency case against PostgreSQL.

## Bugs uncovered

The pagination warning during the hostel-list test showed that this endpoint had no deterministic ordering. With pagination enabled, that could cause records to move between pages. It is fixed by ordering hostels by primary key, covered by a regression test, and committed separately from the pytest suite.
