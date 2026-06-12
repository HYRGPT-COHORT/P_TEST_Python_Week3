from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.cart_schema import AddCartItemRequest, CartItemResponse, CartSummaryResponse, UpdateCartItemRequest
from app.services.cart_service import CartService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/cart", tags=["Cart"])

@router.get("", response_model=list[CartItemResponse])
def get_cart(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    return CartService(db).get_user_cart(current_user.user_id)

@router.post("/add")
def add_to_cart(payload: AddCartItemRequest, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    CartService(db).add_to_cart(current_user.user_id, payload.product_id, payload.quantity)
    return {"message": "Item added to cart successfully"}

@router.put("/update/{cart_item_id}")
def update_cart_item(
    cart_item_id: int,
    payload: UpdateCartItemRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    CartService(db).update_cart_item(current_user.user_id, cart_item_id, payload.quantity)
    return {"message": "Cart item updated successfully"}

@router.delete("/remove/{cart_item_id}")
def remove_cart_item(cart_item_id: int, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    CartService(db).remove_cart_item(current_user.user_id, cart_item_id)
    return {"message": "Cart item removed successfully"}

@router.get("/summary", response_model=CartSummaryResponse)
def get_cart_summary(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    return CartService(db).get_cart_summary(current_user.user_id)
