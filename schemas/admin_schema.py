from pydantic import BaseModel, Field

class CategoryCreateRequest(BaseModel):
    category_name: str = Field(min_length=1)

class CategoryUpdateRequest(BaseModel):
    category_name: str = Field(min_length=1)
