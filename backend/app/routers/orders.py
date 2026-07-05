from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import LinkType, Order, OrderStatus
from app.schemas import OrderCreate, OrderRead, StatusUpdate
from app.state_machine import InvalidTransitionError, validate_transition

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderRead, status_code=201)
def create_order(order_in: OrderCreate, db: Session = Depends(get_db)):
    order = Order(**order_in.model_dump(), status=OrderStatus.requested)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.get("", response_model=list[OrderRead])
def list_orders(
    status: Optional[OrderStatus] = None,
    link_type: Optional[LinkType] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Order)
    if status is not None:
        query = query.filter(Order.status == status)
    if link_type is not None:
        query = query.filter(Order.link_type == link_type)
    return query.order_by(Order.id.desc()).all()


@router.patch("/{order_id}/status", response_model=OrderRead)
def update_order_status(
    order_id: int, status_update: StatusUpdate, db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    try:
        validate_transition(order.status.value, status_update.new_status.value)
    except InvalidTransitionError as e:
        raise HTTPException(status_code=409, detail=str(e))

    order.status = status_update.new_status
    db.commit()
    db.refresh(order)
    return order
