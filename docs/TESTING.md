# Testing

## Configuration

`pytest.ini` uses `config.settings` and discovers `tests/test_*.py`. Coverage is requested for `accounts`, `hostels`, `rooms`, `complaints`, `common`, and `config`.

## Backend tests

PowerShell:

```powershell
$env:DB_ENGINE='sqlite'
python -m pytest -q
```

Verified result:

- `115 passed`
- `1 skipped`
- Package coverage `79%`
- The skipped test is the PostgreSQL-only concurrent final-bed allocation test.

## PostgreSQL/concurrency

```bash
docker compose run --rm backend pytest
```

UNVERIFIED here: this run was not executed because local Compose validation required a process-only secret and Docker/PostgreSQL execution was not used for documentation verification.

## Django check

Verified:

```bash
python manage.py check
```

This passed in the Python 3.12 virtual environment.

## Frontend build

Verified:

```bash
cd frontend
npm run build
```

No browser automation or end-to-end UI suite exists.

## Coverage areas

- JWT login, refresh, logout, malformed/expired tokens, profile access, health.
- Admin, warden, student, and anonymous access.
- Account creation and warden assignment.
- Hostel and room CRUD.
- Student allocation and vacation.
- Complaint scoping and status/delete permissions.
- Positive capacity and duplicate constraints.
- Seed command idempotency.
- PostgreSQL concurrent final-bed allocation.

## Not covered

- Payment/fee functionality: none exists.
- Meals and announcements API behavior: no routes are registered.
- Browser UI workflows or visual regression.
- Email delivery.
- Production TLS and infrastructure behavior.
