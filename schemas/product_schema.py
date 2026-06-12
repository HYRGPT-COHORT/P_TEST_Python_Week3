from pydantic import BaseModel, ConfigDict, Field

class CategoryResponse(BaseModel):
    category_id: int
    category_name: str
    is_active: bool
    model_config = ConfigDict(from_attributes=True)

class ProductResponse(BaseModel):
    product_id: int
    product_name: str
    description: str | None = None
    category_id: int
    category_name: str
    price: float
    available_quantity: int
    product_url: str | None = None
    is_active: bool

class ProductCreateRequest(BaseModel):
    product_name: str
    description: str | None = None
    category_id: int
    price: float = Field(gt=0)
    available_quantity: int = Field(ge=0)
    product_url: str | None = None

class ProductUpdateRequest(BaseModel):
    product_name: str | None = None
    description: str | None = None
    category_id: int | None = None
    price: float | None = Field(default=None, gt=0)
    available_quantity: int | None = Field(default=None, ge=0)
    product_url: str | None = None
    is_active: bool | None = None
