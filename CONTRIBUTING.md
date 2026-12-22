# Contributing

## Scope

Documentation-only changes must not alter application behavior, models, migrations, tests, dependencies, or frontend source. Application changes should be separated from documentation PRs.

## Setup

Follow [docs/SETUP.md](docs/SETUP.md).

## Verification

Run the smallest applicable checks:

```bash
python manage.py check
$env:DB_ENGINE='sqlite'
python -m pytest -q
cd frontend
npm run build
docker compose config --quiet
```

Docker Compose validation needs `SECRET_KEY` in the process environment or `.env`.

## Documentation standards

- Verify endpoints and permissions against URLs, views, serializers, permissions, and tests.
- Do not invent endpoints, roles, fields, or UI behavior.
- Mark commands not run or not safely verifiable as `UNVERIFIED`.
- Record existing inconsistencies in `DOCS_NOTES.md`.
- Never include credentials, access tokens, `.env` contents, or `test_data.txt`.

## Pull request scope

Documentation PRs may modify Markdown and documentation-related assets only. They should not include application source, migrations, test code, dependency changes, generated frontend output, or secrets.
