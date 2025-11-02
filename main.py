from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app import models, database
from app.routers import (
    auth_router,
    dashboard_router,
    medicine_router,
    sales_router,
    inventory_router,
    alerts_router,
    user_router,
    stock_router,
    forecast_router
)
from app.services.scheduler_service import scheduler
from fastapi.responses import JSONResponse
import logging
import sys
import os
from dotenv import load_dotenv
from time import time

# ======================================================
# 🔧 Setup
# ======================================================
load_dotenv()
DEBUG_MODE = os.getenv("DEBUG", "True").lower() == "true"

logging.basicConfig(
    level=logging.DEBUG if DEBUG_MODE else logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# ======================================================
# 🗄️ Database + Scheduler
# ======================================================
try:
    models.Base.metadata.create_all(bind=database.engine)
    logger.info("✅ Database tables created successfully")
except Exception as e:
    logger.error(f"❌ Error creating database tables: {e}")

try:
    scheduler.start()
    logger.info("✅ Scheduler started successfully")
except Exception as e:
    logger.error(f"❌ Error starting scheduler: {e}")

# ======================================================
# 🚀 FastAPI App Initialization
# ======================================================
app = FastAPI(
    title="PharmaTrack API",
    description="💊 AI-Based Pharmacy Demand Level Prediction System",
    version="1.0.0",
    debug=DEBUG_MODE,
)
# ======================================================
# 🌐 CORS Configuration (Universal + DevTunnel + ngrok)
# ======================================================

origins = [
    # ✅ Local development
    "http://localhost:5173",
    "https://localhost:5173",
    "http://127.0.0.1:5173",
    "https://127.0.0.1:5173",

    # ✅ DevTunnel (VS Code / team access)
    "https://wkj7m8ft-8000.inc1.devtunnels.ms",

    # ✅ ngrok (public secure tunnel)
    "https://storiated-nonlocally-jetta.ngrok-free.dev",
]

# ✅ Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,      # Allowed origins list
    allow_credentials=True,     # Allow cookies / auth headers
    allow_methods=["*"],        # Allow all HTTP methods
    allow_headers=["*"],        # Allow all request headers
    expose_headers=["*"],       # Expose all response headers to browser
    max_age=3600,               # Cache preflight requests for 1 hour
)

# ======================================================
# 🧾 Middleware for Request Logging
# ======================================================
@app.middleware("http")
async def log_requests(request, call_next):
    start_time = time()
    path = request.url.path
    method = request.method
    logger.info(f"➡️  {method} {path}")

    try:
        response = await call_next(request)
        duration_ms = int((time() - start_time) * 1000)
        logger.info(f"⬅️  {method} {path} [{response.status_code}] in {duration_ms}ms")
        return response
    except Exception as e:
        import traceback
        duration_ms = int((time() - start_time) * 1000)
        logger.error(f"💥 {method} {path} ERROR in {duration_ms}ms: {e}")
        logger.debug(traceback.format_exc())
        raise

# ======================================================
# 🧩 Include Routers
# ======================================================
app.include_router(auth_router.router)
app.include_router(dashboard_router.router)
app.include_router(medicine_router.router)
app.include_router(sales_router.router)
app.include_router(inventory_router.router)
app.include_router(alerts_router.router)
app.include_router(user_router.router)
app.include_router(stock_router.router)
app.include_router(forecast_router.router)

# ======================================================
# 🏠 Root + Health Routes
# ======================================================
@app.get("/")
def root():
    return {
        "message": "Welcome to PharmaTrack API 👋",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "auth": "/auth",
            "dashboard": "/dashboard",
            "medicines": "/medicines",
            "sales": "/sales",
            "inventory": "/inventory",
            "alerts": "/alerts",
            "forecast": "/forecast",
            "user": "/user"
        },
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "database": "connected"}

# ======================================================
# ⚠️ Global Exception Handler
# ======================================================
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    import traceback
    logger.error(f"🌋 Global exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "type": type(exc).__name__,
            "traceback": traceback.format_exc() if DEBUG_MODE else "Hidden in production"
        },
    )

# ======================================================
# ▶️ Entry Point
# ======================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="debug" if DEBUG_MODE else "info",
    )
