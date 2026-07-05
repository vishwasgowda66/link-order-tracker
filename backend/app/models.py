import enum

from sqlalchemy import Column, Enum, Integer, Numeric, String

from app.database import Base


class LinkType(str, enum.Enum):
    guest_post = "guest_post"
    niche_edit = "niche_edit"


class OrderStatus(str, enum.Enum):
    requested = "requested"
    in_progress = "in_progress"
    live = "live"
    verified = "verified"
    failed = "failed"


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_name = Column(String, nullable=False)
    target_url = Column(String, nullable=False)
    link_type = Column(Enum(LinkType), nullable=False)
    price = Column(Numeric, nullable=False)
    status = Column(
        Enum(OrderStatus), nullable=False, default=OrderStatus.requested
    )
