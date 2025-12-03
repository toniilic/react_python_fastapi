## Frontend (React, TypeScript, Vite)

The frontend is a small React/TypeScript application that consumes the
FastAPI backend.

### Features

- Login and registration forms using the backend auth endpoints.
- Auth context that stores a JWT and attaches it to `axios` requests.
- Dashboard page that shows the current user and subscription status.
- Billing page that lists available plans and starts Stripe Checkout
  via Stripe.js.

### Environment Variables

The app reads configuration from Vite environment variables:

- `VITE_API_URL` – Base URL for the backend API (defaults to
  `http://localhost:8000/api/v1`).
- `VITE_STRIPE_PK` – Stripe publishable key used by Stripe.js.

Create a `.env.local` file in `frontend/` if needed, for example:

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_STRIPE_PK=pk_test_change_me
```

### Running the Frontend Locally

From the `frontend/` directory:

```bash
npm install
npm run dev
```

By default the app runs on `http://localhost:5173` and expects the
backend to be available on `http://localhost:8000`.
