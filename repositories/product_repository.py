from sqlalchemy.orm import Session
from app.models.category import Category
from app.models.product import Product

class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_categories(self) -> list[Category]:
        return self.db.query(Category).filter(Category.is_active == True).order_by(Category.category_name).all()

    def get_all_products(self) -> list[Product]:
        return self.db.query(Product).join(Category).filter(Product.is_active == True, Category.is_active == True).order_by(Product.product_id).all()

    def get_product_by_id(self, product_id: int) -> Product | None:
        return self.db.query(Product).filter(Product.product_id == product_id).first()

    def search_products(self, name: str | None, category: str | None) -> list[Product]:
        query = self.db.query(Product).join(Category).filter(Product.is_active == True, Category.is_active == True)
        if name:
            query = query.filter(Product.product_name.ilike(f"%{name}%"))
        if category:
            query = query.filter(Category.category_name.ilike(f"%{category}%"))
        return query.order_by(Product.product_id).all()

    def create(self, **kwargs) -> Product:
        product = Product(**kwargs)
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def update(self, product: Product) -> Product:
        self.db.commit()
        self.db.refresh(product)
        return product
