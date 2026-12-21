# Publish images to Docker Hub

Docker Hub stores and distributes container images; it does not run the application. This guide publishes the backend and frontend images only. The Compose setup is for a **fake-data-only demo**; do not use it with real student, hostel, or complaint data.

## Image names

By default, Compose tags the images as:

- `armanshikalgar/hostel-backend:1.0`
- `armanshikalgar/hostel-frontend:1.0`

Set `DOCKERHUB_NAMESPACE` or `IMAGE_TAG` in your shell to publish under another namespace or tag.

## Build and push

1. Sign in to Docker Hub in Docker Desktop or run `docker login`.
2. From the repository root, build both application images:

   ```sh
   docker compose build backend frontend
   ```

3. Push them to Docker Hub:

   ```sh
   docker compose push backend frontend
   ```

For Windows PowerShell, optional overrides can be set before building:

```powershell
$env:DOCKERHUB_NAMESPACE = "your-dockerhub-username"
$env:IMAGE_TAG = "1.0"
```

Do not put passwords, tokens, `.env` files, databases, or private data in the image. Runtime secrets belong in a local environment file or a secrets manager, never in the Dockerfile or build arguments.
