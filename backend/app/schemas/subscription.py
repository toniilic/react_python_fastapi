from datetime import datetime

from pydantic import BaseModel


class SubscriptionRead(BaseModel):
    id: int
    user_id: int
    status: str
    plan_id: str
    current_period_end: datetime | None = None

    class Config:
        from_attributes = True
