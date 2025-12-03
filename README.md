## SaaS Billing Example (React + FastAPI + Stripe)

This repository contains a small example of a subscription-based SaaS
application. The focus is on a **backend-centric** architecture using
FastAPI and PostgreSQL, with a light React/TypeScript frontend and
Stripe-hosted subscription flows.

### Problem

Build a web-responsive application where users can:

- Register and log in with email + password.
- Manage an account backed by a relational database.
- Purchase and manage a recurring subscription via Stripe.
- See their current subscription status on a simple dashboard.

### Solution Approach

- **Backend (FastAPI + PostgreSQL)**
  - Async FastAPI app with JWT authentication and user management.
  - Async SQLAlchemy 2.0 models for `User` and `Subscription`.
  - Stripe integration for creating Checkout Sessions, handling
    webhooks, and persisting subscription state.
  - Pydantic v2 schemas with strict request/response validation.
  - Centralized error handling, logging, and a Redis-ready cache
    placeholder.
  - Tests using `pytest` and `pytest-asyncio` with an in-memory
    SQLite database.

- **Frontend (React + TypeScript + Vite)**
  - Basic but modern UI with routes for login, registration,
    dashboard, and billing.
  - Auth context that stores a JWT and attaches it to API requests.
  - Billing page that lists plans, starts Stripe Checkout via
    Stripe.js, and shows basic subscription status.

- **DevOps / CI Skeleton**
  - Example Docker and docker-compose configuration to run the
    backend with PostgreSQL locally.
  - Example Heroku-style `Procfile`.
  - Minimal GitHub Actions workflow to run backend tests and
    frontend build.

For details on running each part of the stack, see `backend/README.md`
and `frontend/README.md`.
