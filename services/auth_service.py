from sqlalchemy.orm import Session
from app.repositories.user_repository import UserRepository
from app.schemas.auth_schema import LoginResponse
from app.schemas.user_schema import UserResponse
from app.utils.exceptions import UnauthorizedException
from app.utils.security import create_access_token, verify_password

class AuthService:
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)

    def login_user(self, email: str, password: str) -> LoginResponse:
        user = self.user_repo.get_by_email(email.lower())
        if not user or not verify_password(password, user.password):
            raise UnauthorizedException("Invalid email or password")
        return LoginResponse(access_token=create_access_token(user), user=UserResponse.model_validate(user))
