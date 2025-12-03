from datetime import datetime, timezone
from typing import Annotated, Dict, List

import stripe
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.auth import CurrentUser
from app.core.config import settings
from app.db.session import get_db
from app.models.subscription import Subscription
from app.models.user import User
from app.schemas.billing import CheckoutSessionCreate, CheckoutSessionResponse, Plan
from app.schemas.subscription import SubscriptionRead


router = APIRouter()


DbSessionDep = Annotated[AsyncSession, Depends(get_db)]

stripe.api_key = settings.STRIPE_API_KEY


PLANS: List[Plan] = [
    Plan(
        id="starter",
        name="Starter",
        price_id="price_starter_example",
        currency="usd",
        amount=1000,
    ),
    Plan(
        id="pro",
        name="Pro",
        price_id="price_pro_example",
        currency="usd",
        amount=3000,
    ),
]

PRICE_ID_TO_PLAN: Dict[str, Plan] = {plan.price_id: plan for plan in PLANS}


@router.get("/plans", response_model=List[Plan])
async def list_plans() -> List[Plan]:
    return PLANS


@router.post("/create-checkout-session", response_model=CheckoutSessionResponse)
async def create_checkout_session(
    payload: CheckoutSessionCreate,
    current_user: CurrentUser,
    db: DbSessionDep,
) -> CheckoutSessionResponse:
    plan = PRICE_ID_TO_PLAN.get(payload.price_id)
    if plan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Unknown price_id",
        )

    if current_user.stripe_customer_id is None:
        customer = await run_in_threadpool(
            stripe.Customer.create,
            email=current_user.email,
        )
        current_user.stripe_customer_id = customer["id"]
        db.add(current_user)
        await db.commit()
        await db.refresh(current_user)

    frontend_base = settings.FRONTEND_BASE_URL or "http://localhost:5173"
    success_url = f"{frontend_base}/billing/success?session_id={{CHECKOUT_SESSION_ID}}"
    cancel_url = f"{frontend_base}/billing/cancelled"

    session = await run_in_threadpool(
        stripe.checkout.Session.create,
        customer=current_user.stripe_customer_id,
        mode="subscription",
        line_items=[{"price": payload.price_id, "quantity": 1}],
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={"plan_id": plan.id},
    )

    return CheckoutSessionResponse(session_id=session["id"])


@router.post("/webhook", status_code=status.HTTP_200_OK)
async def stripe_webhook(request: Request, db: DbSessionDep) -> dict:
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    if sig_header is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing signature header")

    try:
        event = stripe.Webhook.construct_event(
            payload=payload,
            sig_header=sig_header,
            secret=settings.STRIPE_WEBHOOK_SECRET,
        )
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid signature") from None

    event_type = event.get("type")
    data = event.get("data", {}).get("object", {})

    if event_type == "checkout.session.completed":
        customer_id = data.get("customer")
        subscription_id = data.get("subscription")
        plan_id = data.get("metadata", {}).get("plan_id", "unknown")

        if customer_id and subscription_id:
            result = await db.execute(select(User).where(User.stripe_customer_id == customer_id))
            user = result.scalar_one_or_none()
            if user:
                sub = Subscription(
                    user_id=user.id,
                    stripe_subscription_id=subscription_id,
                    status="active",
                    plan_id=plan_id,
                )
                db.add(sub)
                await db.commit()

    elif event_type == "customer.subscription.updated":
        subscription_id = data.get("id")
        status_value = data.get("status")
        period_end_ts = data.get("current_period_end")

        if subscription_id and status_value and period_end_ts:
            result = await db.execute(
                select(Subscription).where(Subscription.stripe_subscription_id == subscription_id)
            )
            sub = result.scalar_one_or_none()
            if sub:
                sub.status = status_value
                sub.current_period_end = datetime.fromtimestamp(period_end_ts, tz=timezone.utc)
                db.add(sub)
                await db.commit()

    elif event_type == "customer.subscription.deleted":
        subscription_id = data.get("id")
        if subscription_id:
            result = await db.execute(
                select(Subscription).where(Subscription.stripe_subscription_id == subscription_id)
            )
            sub = result.scalar_one_or_none()
            if sub:
                sub.status = "canceled"
                db.add(sub)
                await db.commit()

    return {"received": True}


@router.get("/subscriptions/me", response_model=List[SubscriptionRead])
async def my_subscriptions(current_user: CurrentUser, db: DbSessionDep) -> List[SubscriptionRead]:
    result = await db.execute(
        select(Subscription).where(Subscription.user_id == current_user.id)
    )
    subscriptions = result.scalars().all()
    return [SubscriptionRead.model_validate(sub) for sub in subscriptions]
