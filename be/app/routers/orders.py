from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.routers.deps import get_current_user
from app.schemas.order import OrderCreate, OrderStatusUpdate, OrderOut
from app.services import order_service

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def place_order(
    data: OrderCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    order = order_service.place_order(db, user.id, data)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Some items are unavailable or missing",
        )
    return order


@router.get("/mine", response_model=list[OrderOut])
def get_my_orders(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return order_service.get_my_orders(db, user.id)


@router.get("/", response_model=list[OrderOut])
def get_all_orders(
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    return order_service.get_all_orders(db)


@router.patch("/{order_id}/status", response_model=OrderOut)
def update_order_status(
    order_id: int,
    data: OrderStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    order = order_service.update_order_status(db, order_id, user.id, data.status)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid status transition",
        )
    return order
