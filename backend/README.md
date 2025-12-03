## Backend (FastAPI, PostgreSQL, Stripe)

The backend is a FastAPI application that provides:

- User registration and login with JWT-based authentication.
- Endpoints for reading the current user profile.
- Subscription management powered by Stripe Checkout and webhooks.
- Async database access using SQLAlchemy 2.0 and PostgreSQL.

### Layout

- `app/main.py` – FastAPI application factory, CORS, exception handlers.
- `app/core/config.py` – Pydantic v2 settings (database, JWT, Stripe, CORS).
- `app/core/security.py` – Password hashing and JWT helpers.
- `app/core/exceptions.py` – Centralized exception handlers.
- `app/core/logging_config.py` – Logging configuration.
- `app/core/cache.py` – Redis-ready cache placeholder.
- `app/db/session.py` – Async SQLAlchemy engine and session factory.
- `app/db/base.py` – Declarative base and model registration.
- `app/models/*` – ORM models (`User`, `Subscription`).
- `app/schemas/*` – Pydantic request/response models.
- `app/api/v1/auth.py` – Register, login, and `GET /auth/me`.
- `app/api/v1/users.py` – `GET /users/me` profile endpoint.
- `app/api/v1/billing.py` – Plans, Stripe Checkout, webhooks, and
  subscription listing.

### Environment

Create a `.env` file in `backend/` and override as needed:

```env
DATABASE_URL=postgresql+asyncpg://app:app@localhost:5432/saas_app
JWT_SECRET_KEY=change-me
STRIPE_API_KEY=sk_test_change_me
STRIPE_WEBHOOK_SECRET=whsec_change_me
FRONTEND_BASE_URL=http://localhost:5173
```

### Running the Backend Locally

From the `backend/` directory:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate
pip install -r requirements.txt

# Ensure PostgreSQL is running and DATABASE_URL points to it
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000/api/v1`.

### Database and Migrations

SQLAlchemy models target PostgreSQL. Alembic is configured under
`backend/alembic/`, but **migrations are not executed automatically**.
You can generate and run migrations manually, e.g.:

```bash
# example only – run manually when you are ready
alembic upgrade head
```

This keeps migration execution under explicit control.

### Tests

Tests are written with `pytest` and `pytest-asyncio` and use an
in-memory SQLite database with SQLAlchemy's async engine.

From `backend/`:

```bash
pytest
```

The billing tests mock Stripe APIs so no real Stripe calls are
performed during test runs.
