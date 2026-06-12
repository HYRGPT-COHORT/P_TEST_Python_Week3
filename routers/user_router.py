from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.auth_schema import LoginResponse
from app.schemas.user_schema import UserLogin, UserRegister, UserResponse
from app.services.auth_service import AuthService
from app.services.user_service import UserService
from app.utils.dependencies import get_current_user

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.post("/register", response_model=UserResponse)
def register_user(payload: UserRegister, db: Session = Depends(get_db)):
    return UserService(db).register_user(payload)

@router.post("/login", response_model=LoginResponse)
def login_user(payload: UserLogin, db: Session = Depends(get_db)):
    return AuthService(db).login_user(payload.email, payload.password)

@router.get("/me", response_model=UserResponse)
def get_me(current_user = Depends(get_current_user)):
    return current_user
