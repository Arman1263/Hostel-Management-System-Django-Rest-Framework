# Hostel Management Dashboard

The React/Vite client for the Hostel Management System. It uses Axios to call the Django REST API and stores JWT access and refresh tokens in browser storage.

## Development

From this directory, install dependencies and start the Vite server:

```bash
npm install
npm run dev
```

By default, the dashboard calls `http://<current-hostname>:8000/api/`. To override the API origin, define `VITE_API_BASE_URL` before building or starting Vite, for example:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/
```

## Build and lint

```bash
npm run build
npm run lint
```

The production Docker image builds the static Vite bundle and serves it with Nginx.
