from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.order import Order, OrderItem


def create(
    db: Session,
    waiter_id: int,
    table_number: int,
    notes: str | None,
    items: list[dict],
) -> Order:
    total = sum(Decimal(str(i["unit_price"])) * i["quantity"] for i in items)
    order = Order(
        waiter_id=waiter_id,
        table_number=table_number,
        notes=notes,
        total_amount=total,
    )
    db.add(order)
    db.flush()

    for i in items:
        oi = OrderItem(
            order_id=order.id,
            menu_item_id=i["menu_item_id"],
            quantity=i["quantity"],
            unit_price=i["unit_price"],
            notes=i.get("notes"),
        )
        db.add(oi)

    db.commit()
    db.refresh(order)
    return order


def get_by_waiter(db: Session, waiter_id: int) -> list[Order]:
    return db.query(Order).filter(Order.waiter_id == waiter_id).all()


def get_all(db: Session) -> list[Order]:
    return db.query(Order).all()


def get_by_id(db: Session, order_id: int) -> Order | None:
    return db.query(Order).filter(Order.id == order_id).first()


def update_status(db: Session, order: Order, new_status: str) -> Order:
    order.status = new_status
    db.commit()
    db.refresh(order)
    return order
