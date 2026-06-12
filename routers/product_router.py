from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.product_schema import CategoryResponse, ProductResponse
from app.services.product_service import ProductService

router = APIRouter(tags=["Products"])

@router.get("/api/categories", response_model=list[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return ProductService(db).get_categories()

@router.get("/api/products", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    return ProductService(db).get_all_products()

@router.get("/api/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    return ProductService(db).get_product_by_id(product_id)

@router.get("/api/products/search", response_model=list[ProductResponse])
def search_products(
    name: str | None = Query(default=None),
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return ProductService(db).search_products(name, category)
