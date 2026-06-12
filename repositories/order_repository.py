from sqlalchemy.orm import Session
from app.models.order import Order, OrderDetail

class OrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_order(self, user_id: int, payment_method: str, total_amount: float, status: str, external_ref: str) -> Order:
        order = Order(
            user_id=user_id,
            payment_method=payment_method,
            total_amount=total_amount,
            status=status,
            external_ref=external_ref,
        )
        self.db.add(order)
        self.db.flush()
        return order

    def create_order_detail(self, order_id: int, product_id: int, quantity: int, price: float) -> OrderDetail:
        detail = OrderDetail(order_id=order_id, product_id=product_id, quantity=quantity, price=price)
        self.db.add(detail)
        return detail

    def get_orders_by_user(self, user_id: int) -> list[Order]:
        return self.db.query(Order).filter(Order.user_id == user_id).order_by(Order.order_id.desc()).all()

    def get_order_by_id(self, order_id: int) -> Order | None:
        return self.db.query(Order).filter(Order.order_id == order_id).first()

    def get_all_orders(self) -> list[Order]:
        return self.db.query(Order).order_by(Order.order_id.desc()).all()

    def commit(self) -> None:
        self.db.commit()

    def refresh(self, order: Order) -> None:
        self.db.refresh(order)
