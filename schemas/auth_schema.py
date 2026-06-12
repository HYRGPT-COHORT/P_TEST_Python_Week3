from pydantic import BaseModel
from app.schemas.user_schema import UserResponse

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
