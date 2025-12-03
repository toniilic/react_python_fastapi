from datetime import datetime, timezone
from typing import Any

import pytest
from httpx import AsyncClient


class DummyStripeSession:
    def __init__(self, url: str) -> None:
        self.url = url


@pytest.mark.asyncio
async def test_create_checkout_session_and_webhook(monkeypatch: Any, client: AsyncClient) -> None:
    # Register and login to get token
    await client.post(
        "/api/v1/auth/register",
        json={"email": "bill@example.com", "password": "secret123"},
    )
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "bill@example.com", "password": "secret123"},
    )
    token = login_resp.json()["access_token"]

    # Mock Stripe customer and session creation
    created_customers: list[dict[str, Any]] = []

    def fake_customer_create(**kwargs: Any) -> dict[str, Any]:
        customer = {"id": "cus_test", **kwargs}
        created_customers.append(customer)
        return customer

    def fake_session_create(**kwargs: Any) -> dict[str, Any]:
        return {"id": "cs_test", "url": "https://stripe.example/checkout"}

    import stripe as stripe_mod

    monkeypatch.setattr(stripe_mod.Customer, "create", fake_customer_create)
    monkeypatch.setattr(stripe_mod.checkout.Session, "create", fake_session_create)

    # Hit billing create-checkout-session
    resp = await client.post(
        "/api/v1/billing/create-checkout-session",
        json={"price_id": "price_starter_example"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "checkout_url" in data

    # Mock Webhook.construct_event to bypass signature verification
    def fake_construct_event(payload: bytes, sig_header: str, secret: str) -> dict[str, Any]:  # noqa: ARG001
        return {
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "customer": "cus_test",
                    "subscription": "sub_test",
                    "metadata": {"plan_id": "starter"},
                }
            },
        }

    monkeypatch.setattr(stripe_mod.Webhook, "construct_event", staticmethod(fake_construct_event))

    webhook_resp = await client.post(
        "/api/v1/billing/webhook",
        content=b"{}",
        headers={"stripe-signature": "dummy"},
    )
    assert webhook_resp.status_code == 200, webhook_resp.text

    # After webhook, the user should have an active subscription
    subs_resp = await client.get(
        "/api/v1/billing/subscriptions/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert subs_resp.status_code == 200
    subs = subs_resp.json()
    assert len(subs) == 1
    assert subs[0]["status"] == "active"
