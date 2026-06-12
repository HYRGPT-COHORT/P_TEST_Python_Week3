from sqlalchemy.orm import Session
from app.models.cart import CartItem

class CartRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_user_cart(self, user_id: int) -> list[CartItem]:
        return self.db.query(CartItem).filter(CartItem.user_id == user_id).order_by(CartItem.cart_item_id).all()

    def get_by_id(self, cart_item_id: int) -> CartItem | None:
        return self.db.query(CartItem).filter(CartItem.cart_item_id == cart_item_id).first()

    def get_user_product_cart_item(self, user_id: int, product_id: int) -> CartItem | None:
        return self.db.query(CartItem).filter(
            CartItem.user_id == user_id,
            CartItem.product_id == product_id,
        ).first()

    def create(self, user_id: int, product_id: int, quantity: int) -> CartItem:
        item = CartItem(user_id=user_id, product_id=product_id, quantity=quantity)
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update_quantity(self, item: CartItem, quantity: int) -> CartItem:
        item.quantity = quantity
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item: CartItem) -> None:
        self.db.delete(item)
        self.db.commit()

    def clear_user_cart(self, user_id: int) -> None:
        items = self.get_user_cart(user_id)
        for item in items:
            self.db.delete(item)
        self.db.commit()
