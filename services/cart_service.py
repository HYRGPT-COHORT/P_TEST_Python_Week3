from sqlalchemy.orm import Session
from app.repositories.cart_repository import CartRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.user_repository import UserRepository
from app.schemas.cart_schema import CartItemResponse, CartSummaryResponse
from app.utils.exceptions import BadRequestException, NotFoundException

class CartService:
    def __init__(self, db: Session):
        self.cart_repo = CartRepository(db)
        self.user_repo = UserRepository(db)
        self.product_repo = ProductRepository(db)

    def get_user_cart(self, user_id: int):
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        items = self.cart_repo.get_user_cart(user_id)
        return [self._map_cart_item(item) for item in items]

    def add_to_cart(self, user_id: int, product_id: int, quantity: int):
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        product = self.product_repo.get_product_by_id(product_id)
        if not product or not product.is_active:
            raise NotFoundException("Product not found")
        existing = self.cart_repo.get_user_product_cart_item(user_id, product_id)
        new_quantity = quantity + existing.quantity if existing else quantity
        if new_quantity > product.available_quantity:
            raise BadRequestException("Quantity cannot exceed available stock")
        if existing:
            self.cart_repo.update_quantity(existing, new_quantity)
        else:
            self.cart_repo.create(user_id, product_id, quantity)

    def update_cart_item(self, user_id: int, cart_item_id: int, quantity: int):
        item = self.cart_repo.get_by_id(cart_item_id)
        if not item or item.user_id != user_id:
            raise NotFoundException("Cart item not found")
        if quantity > item.product.available_quantity:
            raise BadRequestException("Quantity cannot exceed available stock")
        self.cart_repo.update_quantity(item, quantity)

    def remove_cart_item(self, user_id: int, cart_item_id: int):
        item = self.cart_repo.get_by_id(cart_item_id)
        if not item or item.user_id != user_id:
            raise NotFoundException("Cart item not found")
        self.cart_repo.delete(item)

    def get_cart_summary(self, user_id: int):
        items = self.get_user_cart(user_id)
        return CartSummaryResponse(
            items_count=len(items),
            total_quantity=sum(item.quantity for item in items),
            subtotal=round(sum(item.line_total for item in items), 2),
        )

    def _map_cart_item(self, item) -> CartItemResponse:
        price = float(item.product.price)
        return CartItemResponse(
            cart_item_id=item.cart_item_id,
            product_id=item.product_id,
            product_name=item.product.product_name,
            price=price,
            quantity=item.quantity,
            line_total=round(price * item.quantity, 2),
        )
