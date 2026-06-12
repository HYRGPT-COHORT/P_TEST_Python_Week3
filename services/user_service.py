from sqlalchemy.orm import Session
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserRegister
from app.utils.exceptions import BadRequestException
from app.utils.helpers import is_valid_mobile
from app.utils.security import hash_password

class UserService:
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)

    def register_user(self, payload: UserRegister):
        if not payload.name.strip():
            raise BadRequestException("Name cannot be empty")
        if not is_valid_mobile(payload.mobile):
            raise BadRequestException("Mobile must be numeric and valid length")
        existing = self.user_repo.get_by_email(payload.email.lower())
        if existing:
            raise BadRequestException("Email already exists")
        return self.user_repo.create(
            name=payload.name.strip(),
            email=payload.email.lower(),
            password=hash_password(payload.password),
            mobile=payload.mobile,
        )
