from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import schemas, crud, database, auth
from app.services.alert_service import AlertService
from typing import List

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

# Dependency for DB session
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Dependency for current user
def get_current_user(db: Session = Depends(get_db), token: str = Depends(auth.oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = auth.decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    email: str = payload.get("sub")
    if email is None:
        raise credentials_exception
    
    user = crud.get_user_by_email(db, email)
    if user is None:
        raise credentials_exception
    
    return user

@router.get("/summary")
def get_dashboard_summary(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard summary data"""
    try:
        summary = crud.get_dashboard_summary(db)
        return {
            "success": True,
            "data": {
                "total_medicines": summary["total_medicines"],
                "expiring_soon": summary["expiring_soon"],
                "low_stock_items": summary["low_stock_items"],
                "last_updated": "today"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts")
def get_dashboard_alerts(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get active alerts for dashboard"""
    try:
        alert_service = AlertService(db)
        alerts = alert_service.get_dashboard_alerts(limit=10)
        return {"success": True, "data": {"alerts": alerts, "total_count": len(alerts)}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/forecast-summary")
def get_demand_forecast(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI demand forecast summary"""
    try:
        # For now, return mock data since AI model is not integrated yet
        # This will be replaced with actual AI predictions later
        forecast_data = [
            {
                "medicine_id": 5,
                "medicine_name": "Paracetamol 500mg",
                "current_stock": 15,
                "predicted_demand": 85,
                "trend": "increasing",
                "message": "Increasing demand in coming days"
            },
            {
                "medicine_id": 10,
                "medicine_name": "Cetirizine 10mg",
                "current_stock": 45,
                "predicted_demand": 30,
                "trend": "stable",
                "message": "Stable demand expected"
            },
            {
                "medicine_id": 7,
                "medicine_name": "Ibuprofen 200mg",
                "current_stock": 20,
                "predicted_demand": 55,
                "trend": "rising",
                "message": "Rising demand predicted"
            },
            {
                "medicine_id": 3,
                "medicine_name": "Amoxicillin 250mg",
                "current_stock": 8,
                "predicted_demand": 18,
                "trend": "decreasing",
                "message": "Decreasing demand observed"
            },
            {
                "medicine_id": 15,
                "medicine_name": "Vitamin D3 1000IU",
                "current_stock": 107,
                "predicted_demand": 120,
                "trend": "seasonal_increase",
                "message": "Seasonal increase anticipated"
            }
        ]

        return {"success": True, "data": {"forecasts": forecast_data}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate-alerts")
def generate_alerts(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate all types of alerts"""
    try:
        alert_service = AlertService(db)
        alerts = alert_service.generate_all_alerts()
        
        total_alerts = sum(len(alert_list) for alert_list in alerts.values())
        
        return {
            "message": f"Generated {total_alerts} new alerts",
            "alerts": alerts,
            "total_alerts": total_alerts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))