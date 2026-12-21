# Docker Hub images and demo

Docker Hub stores and distributes these images; it does not run the application. Use Docker Compose to pull the images and run the complete stack locally. This setup is for a **fake-data-only demo**; never use it with real student, hostel, or complaint data.

## Images

- Backend: [Docker Hub](https://hub.docker.com/r/armanshikalgar/hostel-backend) — `armanshikalgar/hostel-backend:1.0`
- Frontend: [Docker Hub](https://hub.docker.com/r/armanshikalgar/hostel-frontend) — `armanshikalgar/hostel-frontend:1.0`

## Run the images from scratch

Requirements: Docker Desktop (or Docker Engine) with the Compose plugin.

1. Clone the repository and enter its folder:

   ```sh
   git clone https://github.com/Arman1263/Hostel-Management-System-Django-Rest-Framework.git
   cd Hostel-Management-System-Django-Rest-Framework
   ```

2. Create your local environment file:

   macOS/Linux:

   ```sh
   cp .env.example .env
   ```

   Windows PowerShell:

   ```powershell
   Copy-Item .env.example .env
   ```

   Edit `.env` and set unique values for `SECRET_KEY`, `POSTGRES_PASSWORD`, and `SEED_ADMIN_PASSWORD`. Keep this file private; never publish its values.

3. Pull the published images and start the stack without building from source:

   ```sh
   docker compose pull
   docker compose up --no-build -d
   ```

   Compose starts PostgreSQL, runs the database migrations, creates fake demo records, collects static files, and starts the API and dashboard.

4. Check container status and startup output:

   ```sh
   docker compose ps
   docker compose logs -f backend
   ```

   The backend log should show migrations and then Gunicorn starting. Press `Ctrl+C` to stop following logs; the containers keep running. To view frontend logs, use `docker compose logs -f frontend`.

5. Open the dashboard and verify the API:

   - Dashboard: <http://localhost:3000>
   - API health check: <http://localhost:8000/api/health/>
   - Django admin: <http://localhost:8000/admin/>

   In Windows PowerShell, check the API response with:

   ```powershell
   Invoke-RestMethod http://localhost:8000/api/health/
   ```

   The expected response is `{"status":"ok"}`. Sign in to the seeded admin account as `admin@hostel.local` using the password you set in `SEED_ADMIN_PASSWORD`.

## Stop the demo

Stop and remove the containers while keeping the database volume:

```sh
docker compose down
```

To also delete the demo database volume and its data, run `docker compose down -v`.

## Publish updated images

Sign in to Docker Hub with `docker login`, then from the repository root run:

```sh
docker compose build backend frontend
docker compose push backend frontend
```

Optional PowerShell overrides:

```powershell
$env:DOCKERHUB_NAMESPACE = "your-dockerhub-username"
$env:IMAGE_TAG = "1.0"
```

Do not put passwords, tokens, `.env` files, databases, or private data in an image. Runtime secrets belong in a local environment file or a secrets manager, never in the Dockerfile or build arguments.
