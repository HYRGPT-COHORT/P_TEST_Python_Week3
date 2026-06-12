from sqlalchemy.orm import Session
from app.models.category import Category

class CategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all_active(self) -> list[Category]:
        return self.db.query(Category).filter(Category.is_active == True).order_by(Category.category_name).all()

    def get_by_id(self, category_id: int) -> Category | None:
        return self.db.query(Category).filter(Category.category_id == category_id).first()

    def get_by_name(self, category_name: str) -> Category | None:
        return self.db.query(Category).filter(Category.category_name == category_name).first()

    def create(self, category_name: str) -> Category:
        category = Category(category_name=category_name)
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category

    def update_name(self, category: Category, category_name: str) -> Category:
        category.category_name = category_name
        self.db.commit()
        self.db.refresh(category)
        return category
