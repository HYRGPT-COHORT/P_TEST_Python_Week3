from sqlalchemy.orm import Session
from app.repositories.category_repository import CategoryRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.product_schema import ProductResponse
from app.utils.exceptions import BadRequestException, NotFoundException

class AdminService:
    def __init__(self, db: Session):
        self.category_repo = CategoryRepository(db)
        self.product_repo = ProductRepository(db)

    def create_category(self, category_name: str):
        if self.category_repo.get_by_name(category_name):
            raise BadRequestException("Category already exists")
        return self.category_repo.create(category_name)

    def update_category(self, category_id: int, category_name: str):
        category = self.category_repo.get_by_id(category_id)
        if not category:
            raise NotFoundException("Category not found")
        return self.category_repo.update_name(category, category_name)

    def create_product(self, payload):
        category = self.category_repo.get_by_id(payload.category_id)
        if not category or not category.is_active:
            raise NotFoundException("Category not found")
        product = self.product_repo.create(**payload.model_dump())
        return self._map_product(product)

    def update_product(self, product_id: int, payload):
        product = self.product_repo.get_product_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")
        data = payload.model_dump(exclude_none=True)
        if "category_id" in data:
            category = self.category_repo.get_by_id(data["category_id"])
            if not category or not category.is_active:
                raise NotFoundException("Category not found")
        for key, value in data.items():
            setattr(product, key, value)
        product = self.product_repo.update(product)
        return self._map_product(product)

    def deactivate_product(self, product_id: int):
        product = self.product_repo.get_product_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")
        product.is_active = False
        self.product_repo.update(product)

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
