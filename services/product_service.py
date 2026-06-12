from sqlalchemy.orm import Session
from app.repositories.product_repository import ProductRepository
from app.schemas.product_schema import ProductResponse
from app.utils.exceptions import NotFoundException

class ProductService:
    def __init__(self, db: Session):
        self.product_repo = ProductRepository(db)

    def get_categories(self):
        return self.product_repo.get_categories()

    def get_all_products(self):
        return [self._map_product(product) for product in self.product_repo.get_all_products()]

    def get_product_by_id(self, product_id: int):
        product = self.product_repo.get_product_by_id(product_id)
        if not product or not product.is_active:
            raise NotFoundException("Product not found")
        return self._map_product(product)

    def search_products(self, name: str | None, category: str | None):
        return [self._map_product(product) for product in self.product_repo.search_products(name, category)]

    def _map_product(self, product) -> ProductResponse:
        return ProductResponse(
            product_id=product.product_id,
            product_name=product.product_name,
            description=product.description,
            category_id=product.category_id,
            category_name=product.category.category_name,
            price=float(product.price),
            available_quantity=product.available_quantity,
            product_url=product.product_url,
            is_active=product.is_active,
        )
