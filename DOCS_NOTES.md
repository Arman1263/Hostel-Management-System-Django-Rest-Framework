# Documentation notes

This file records source inconsistencies, existing documentation contradictions, and verification limitations. Application code was not changed.

## Contradictions

1. Existing `README.md` says meals and announcements are additional features, but those apps have no URL registrations or API routes.
2. Existing `README.md` presents hostel and room management as React dashboard capabilities. The frontend does not call hostel or room endpoints.
3. Existing `TESTING.md` reports `114 passed, 1 skipped`; the verified SQLite run reports `115 passed, 1 skipped`.
4. Existing `TESTING.md` says a Compose/PostgreSQL run reported `115 passed`. That run was not rerun or independently present in this worktree.
5. Existing `DEPLOYMENT.md` describes Vercel deployment, but no Vercel configuration is checked in and `render.yaml` defines only the backend plus PostgreSQL.
6. Existing image instructions reference `armanshikalgar/hostel-backend:1.0` and `armanshikalgar/hostel-frontend:1.0`, but Compose and Render do not use them.
7. Existing text describes password setup through `changepassword`; seed users may instead receive unusable passwords when seed password variables are omitted.
8. Existing `AUDIT.md` is historical and marks findings fixed; it is not a live security guarantee.

## UNVERIFIED

- `docker compose run --rm backend pytest`
- Docker Hub pull/tag availability
- Render Blueprint deployment
- Vercel deployment
- Live HTTPS/CORS/static behavior
- Browser/E2E behavior
- PostgreSQL-only concurrent allocation test

## Verified

- `python manage.py check` passed.
- SQLite pytest equivalent passed: `115 passed, 1 skipped`.
- `docker compose config --quiet` passed with a process-only `SECRET_KEY`.
- `npm run build` in `frontend/` passed.
- URLs, models, serializers, views, permissions, tests, settings, Compose, Dockerfiles, Render, env example, and frontend API calls were cross-read.

## Known implementation notes

- The access token is stored in `localStorage`; the frontend does not persist the refresh token.
- API fallback URL is derived from `window.location.hostname`, so `VITE_API_BASE_URL` is needed for HTTPS deployments.
- The frontend does not expose hostel, room, warden, or allocation management.
- Warden/hostel and student/room relationships are one-to-one.
