import asyncio
import uuid
from fastapi import BackgroundTasks
from sqlalchemy.orm import Session
from app.repositories.cart_repository import CartRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.user_repository import UserRepository
from app.schemas.order_schema import CheckoutResponse, OrderDetailItemResponse, OrderDetailsResponse, OrderHistoryResponse
from app.utils.exceptions import BadRequestException, NotFoundException, UnauthorizedException
from app.utils.helpers import VALID_PAYMENT_METHODS
from app.utils.logger import audit_log, send_order_email

class OrderService:
    def __init__(self, db: Session):
        self.cart_repo = CartRepository(db)
        self.order_repo = OrderRepository(db)
        self.user_repo = UserRepository(db)

    async def checkout(self, user_id: int, payment_method: str, background_tasks: BackgroundTasks):
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        method = payment_method.lower()
        if method not in VALID_PAYMENT_METHODS:
            raise BadRequestException("Payment method must be valid")
        cart_items = self.cart_repo.get_user_cart(user_id)
        if not cart_items:
            raise BadRequestException("User must have at least one cart item before checkout")

        total_amount = 0.0
        for item in cart_items:
            if item.quantity > item.product.available_quantity:
                raise BadRequestException("Ordered quantity must not exceed available quantity")
            total_amount += float(item.product.price) * item.quantity

        payment_ref = await self._simulate_payment(method)
        order = self.order_repo.create_order(
            user_id=user_id,
            payment_method=method,
            total_amount=round(total_amount, 2),
            status="confirmed",
            external_ref=payment_ref,
        )

        for item in cart_items:
            self.order_repo.create_order_detail(
                order_id=order.order_id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=float(item.product.price),
            )
            item.product.available_quantity -= item.quantity

        self.cart_repo.clear_user_cart(user_id)
        self.order_repo.commit()
        self.order_repo.refresh(order)

        background_tasks.add_task(send_order_email, user.email, order.order_id)
        background_tasks.add_task(audit_log, user.email, "checkout", f"order:{order.order_id}")

        return CheckoutResponse(
            message="Order placed successfully",
            order_id=order.order_id,
            total_amount=float(order.total_amount),
            payment_ref=payment_ref,
        )

    def get_order_history(self, user_id: int):
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        orders = self.order_repo.get_orders_by_user(user_id)
        return [
            OrderHistoryResponse(
                order_id=order.order_id,
                user_id=order.user_id,
                order_date=order.order_date,
                payment_method=order.payment_method,
                total_amount=float(order.total_amount),
                status=order.status,
                external_ref=order.external_ref,
            )
            for order in orders
        ]

    def get_order_details(self, requester_id: int, requester_role: str, order_id: int):
        order = self.order_repo.get_order_by_id(order_id)
        if not order:
            raise NotFoundException("Order not found")
        if requester_role == "customer" and order.user_id != requester_id:
            raise UnauthorizedException("Not allowed to view this order")
        items = [
            OrderDetailItemResponse(
                product_id=detail.product_id,
                product_name=detail.product.product_name,
                quantity=detail.quantity,
                price=float(detail.price),
            )
            for detail in order.order_details
        ]
        return OrderDetailsResponse(
            order_id=order.order_id,
            user_id=order.user_id,
            order_date=order.order_date,
            payment_method=order.payment_method,
            total_amount=float(order.total_amount),
            status=order.status,
            external_ref=order.external_ref,
            items=items,
        )

    def get_all_orders(self):
        orders = self.order_repo.get_all_orders()
        return [
            OrderHistoryResponse(
                order_id=order.order_id,
                user_id=order.user_id,
                order_date=order.order_date,
                payment_method=order.payment_method,
                total_amount=float(order.total_amount),
                status=order.status,
                external_ref=order.external_ref,
            )
            for order in orders
        ]

    async def _simulate_payment(self, payment_method: str) -> str:
        await asyncio.sleep(0.15)
        return f"{payment_method.upper()}-{uuid.uuid4().hex[:8]}"
