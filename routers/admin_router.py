from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.admin_schema import CategoryCreateRequest, CategoryUpdateRequest
from app.schemas.product_schema import CategoryResponse, ProductCreateRequest, ProductResponse, ProductUpdateRequest
from app.services.admin_service import AdminService
from app.utils.dependencies import require_roles

router = APIRouter(prefix="/api/admin", tags=["Admin"], dependencies=[Depends(require_roles("admin"))])

@router.post("/categories", response_model=CategoryResponse)
def create_category(payload: CategoryCreateRequest, db: Session = Depends(get_db)):
    return AdminService(db).create_category(payload.category_name)

@router.put("/categories/{category_id}", response_model=CategoryResponse)
def update_category(category_id: int, payload: CategoryUpdateRequest, db: Session = Depends(get_db)):
    return AdminService(db).update_category(category_id, payload.category_name)

@router.post("/products", response_model=ProductResponse)
def create_product(payload: ProductCreateRequest, db: Session = Depends(get_db)):
    return AdminService(db).create_product(payload)

@router.put("/products/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, payload: ProductUpdateRequest, db: Session = Depends(get_db)):
    return AdminService(db).update_product(product_id, payload)

@router.delete("/products/{product_id}")
def deactivate_product(product_id: int, db: Session = Depends(get_db)):
    AdminService(db).deactivate_product(product_id)
    return {"message": "Product deactivated successfully"}
