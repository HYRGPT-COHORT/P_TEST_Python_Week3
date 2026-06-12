from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.order_schema import CheckoutRequest, CheckoutResponse, OrderDetailsResponse, OrderHistoryResponse
from app.services.order_service import OrderService
from app.utils.dependencies import get_current_user, require_roles

router = APIRouter(prefix="/api/orders", tags=["Orders"])

@router.post("/checkout", response_model=CheckoutResponse)
async def checkout(
    payload: CheckoutRequest,
    background_tasks: BackgroundTasks,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await OrderService(db).checkout(current_user.user_id, payload.payment_method, background_tasks)

@router.get("/me", response_model=list[OrderHistoryResponse])
def get_order_history(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    return OrderService(db).get_order_history(current_user.user_id)

@router.get("/details/{order_id}", response_model=OrderDetailsResponse)
def get_order_details(order_id: int, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    return OrderService(db).get_order_details(current_user.user_id, current_user.role, order_id)

@router.get("/admin/summary", response_model=list[OrderHistoryResponse])
def get_admin_order_summary(_: object = Depends(require_roles("admin", "support")), db: Session = Depends(get_db)):
    return OrderService(db).get_all_orders()
