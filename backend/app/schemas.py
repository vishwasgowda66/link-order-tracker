from pydantic import BaseModel, ConfigDict, field_validator

from app.models import LinkType, OrderStatus


class OrderCreate(BaseModel):
    client_name: str
    target_url: str
    link_type: LinkType
    price: float

    @field_validator("client_name", "target_url")
    @classmethod
    def not_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be empty")
        return value

    @field_validator("price")
    @classmethod
    def price_positive(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("must be > 0")
        return value


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    client_name: str
    target_url: str
    link_type: LinkType
    price: float
    status: OrderStatus


class StatusUpdate(BaseModel):
    new_status: OrderStatus
