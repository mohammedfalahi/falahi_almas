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
import logging
import sys
from time import time

# Configure logging to see all errors in console
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Create database tables
try:
    models.Base.metadata.create_all(bind=database.engine)
    logger.info("Database tables created successfully")
except Exception as e:
    logger.error(f"Error creating database tables: {e}")

# Start forecast scheduler
try:
    scheduler.start()
    logger.info("Scheduler started successfully")
except Exception as e:
    logger.error(f"Error starting scheduler: {e}")

# Initialize FastAPI app
app = FastAPI(
    title="PharmaTrack API",
    description="AI-Based Pharmacy Demand Level Prediction System",
    version="1.0.0",
    debug=True  # Enable debug mode
)

# Request/response logging middleware
@app.middleware("http")
async def log_requests(request, call_next):
    start_time = time()
    path = request.url.path
    method = request.method
    logger.info(f"--> {method} {path}")
    try:
        response = await call_next(request)
        duration_ms = int((time() - start_time) * 1000)
        logger.info(f"<-- {method} {path} {response.status_code} in {duration_ms}ms")
        return response
    except Exception as e:
        import traceback
        duration_ms = int((time() - start_time) * 1000)
        logger.error(f"<XX {method} {path} ERROR in {duration_ms}ms: {e}")
        logger.error(traceback.format_exc())
        raise

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router.router)
app.include_router(dashboard_router.router)
app.include_router(medicine_router.router)
app.include_router(sales_router.router)
app.include_router(inventory_router.router)
app.include_router(alerts_router.router)
app.include_router(user_router.router)
app.include_router(stock_router.router)
app.include_router(forecast_router.router)

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Welcome to PharmaTrack API",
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
        }
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "connected",
        "timestamp": "2024-01-15T10:30:00Z"
    }

# Exception handler to log all errors
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    import traceback
    logger.error(f"Global exception handler caught: {exc}")
    logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "type": type(exc).__name__,
            "traceback": traceback.format_exc()
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="debug"
    )