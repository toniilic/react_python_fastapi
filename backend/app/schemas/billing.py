from pydantic import BaseModel


class Plan(BaseModel):
    id: str
    name: str
    price_id: str
    currency: str
    amount: int


class CheckoutSessionCreate(BaseModel):
    price_id: str


class CheckoutSessionResponse(BaseModel):
    session_id: str
