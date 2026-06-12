import os
from fastapi import FastAPI
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import category, product, user, cart, order
from app.models.user import User
from app.routers.admin_router import router as admin_router
from app.routers.cart_router import router as cart_router
from app.routers.order_router import router as order_router
from app.routers.product_router import router as product_router
from app.routers.user_router import router as user_router
from app.utils.logger import RequestLogMiddleware, register_handlers
from app.utils.security import hash_password

app = FastAPI(title="Week 3 Online Shopping API", version="1.0.0")
app.add_middleware(RequestLogMiddleware)
register_handlers(app)

app.include_router(user_router)
app.include_router(product_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(admin_router)

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")
    if admin_email and admin_password:
        db = SessionLocal()
        try:
            existing = db.query(User).filter(User.email == admin_email.lower()).first()
            if not existing:
                db.add(
                    User(
                        name="Admin User",
                        email=admin_email.lower(),
                        password=hash_password(admin_password),
                        mobile="9999999999",
                        role="admin",
                    )
                )
                db.commit()
        finally:
            db.close()

@app.get("/health")
def health():
    return {"status": "ok"}
