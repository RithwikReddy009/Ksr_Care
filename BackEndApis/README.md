# KSR Care Backend

## Local startup

1. Copy `.env.example` to `.env`.
2. Set the MySQL credentials and JWT secret.
3. Install dependencies:
   `python -m pip install -r requirements.txt`
4. Start the API:
   `python -m uvicorn "FastApi's.main:app" --host 127.0.0.1 --port 8000`

Run from the repository root or use the module name `BackEndApis.FastApi's.main:app`.

## Database migrations

Use Alembic for every database schema change:

- Create a new migration: `alembic revision --autogenerate -m "description"`
- Apply migrations: `alembic upgrade head`
- Roll back one migration: `alembic downgrade -1`

For an existing database created by the original code, review the migration and stamp the baseline once:
`alembic stamp 20261222_1200`

Do not use `Base.metadata.create_all()` for deployed schema changes.

## Production deployment

- Terminate HTTPS at a trusted reverse proxy such as Nginx or IIS and forward only the internal HTTP connection.
- Set `ENVIRONMENT=production`, a cryptographically strong `SECRET_KEY`, a production `CORS_ORIGINS` allowlist, `DATABASE_*` values, and JWT issuer/audience values.
- Keep `.env` and database credentials outside source control.
- Rotate JWT secrets and database passwords through the deployment secret manager.
- Run migrations as a release/pre-deployment job, before starting the new API instances.
- Restrict MySQL network access to the backend hosts.
- Set `REDIS_URL` when running more than one API instance so login lockouts are shared across instances.
- Set `ADMIN_USERNAME` and `ADMIN_PASSWORD` before first production startup. The account is created once and never overwritten.
- Set `ADMIN_EMAIL` as well when seeding an administrator account. Patients and onboarded doctors provide an email and can sign in with either username or email.

## Tests

Run `python -m pytest BackEndApis/tests -v` from the repository root.
