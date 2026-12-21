# Public demo deployment

This deployment is for a **public portfolio demo with fake data only**. Render's free web service can sleep after 15 minutes without traffic, and a free Render PostgreSQL database expires 30 days after creation. Do not store real student, hostel, or complaint data on this setup.

## 1. Deploy the API and database on Render

1. Make sure the deployment-ready code is merged into `main` before creating provider resources.
2. In Render, create a **Blueprint** from this repository and select the `main` branch. Render reads `render.yaml` to create the free Docker web service and PostgreSQL database.
3. Render generates and stores a unique `SECRET_KEY` and demo admin password for the service. They are never stored in the repository. Manage or rotate `SEED_ADMIN_PASSWORD` in Render's Environment settings; use a password manager if you set a value manually.
4. After the deploy completes, open `https://<render-service>.onrender.com/api/health/`; the response should be `{"status":"ok"}`.

The API service runs migrations, creates fake demo records with the seed command, collects Django static assets, and starts Gunicorn. WhiteNoise serves the Django admin static assets. The seed command contains no default passwords; Render generates the demo admin password and provides it to the service.

## 2. Deploy the dashboard on Vercel

1. Import the same GitHub repository into Vercel.
2. Set **Root Directory** to `frontend`. Vercel should detect Vite; use `npm install` and `npm run build` if prompted, with `dist` as the output directory.
3. Add the production environment variable:

   ```text
   VITE_API_BASE_URL=https://<render-service>.onrender.com/api/
   ```

4. Deploy and copy the resulting Vercel origin, for example `https://<project>.vercel.app` (no trailing path).
5. In Render's API service environment, set `CORS_ALLOWED_ORIGINS` to that exact Vercel origin, then redeploy the API.

## 3. Verify the public demo

- Confirm the Vercel dashboard loads over HTTPS.
- Sign in using the demo admin email shown in Render's `SEED_ADMIN_EMAIL` value and the password supplied privately to Render.
- Verify API requests succeed from the dashboard and confirm role-based flows using only fabricated accounts and records.
- Never publish admin credentials in README files, screenshots, issue comments, or source code.

## Later: persistent production deployment

For real hostel use, choose a paid database plan with backups and no short expiry, a non-sleeping backend plan, and a suitable privacy/data-retention policy. Disable demo seeding, create the initial administrator through a secure one-time process, rotate credentials, and test backup restoration before loading real data.
