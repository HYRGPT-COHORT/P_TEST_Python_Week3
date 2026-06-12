import json
import logging
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("week3")

class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        started = time.time()
        response = await call_next(request)
        logger.info(json.dumps({
            "path": request.url.path,
            "method": request.method,
            "status_code": response.status_code,
            "duration_ms": round((time.time() - started) * 1000, 2),
        }))
        return response

def register_handlers(app: FastAPI):
    @app.exception_handler(Exception)
    async def generic_exception_handler(_: Request, exc: Exception):
        logger.exception("unhandled_error", exc_info=exc)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

async def send_order_email(email: str, order_id: int):
    logger.info(json.dumps({"event": "email_queued", "email": email, "order_id": order_id}))

def audit_log(actor: str, action: str, entity: str):
    logger.info(json.dumps({"event": "audit", "actor": actor, "action": action, "entity": entity}))
