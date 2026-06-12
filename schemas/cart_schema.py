from pydantic import BaseModel, Field

class AddCartItemRequest(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(gt=0)

class CartItemResponse(BaseModel):
    cart_item_id: int
    product_id: int
    product_name: str
    price: float
    quantity: int
    line_total: float

class CartSummaryResponse(BaseModel):
    items_count: int
    total_quantity: int
    subtotal: float
