from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app import database, schemas, crud
from app.services.forecast_service import ForecastService

router = APIRouter(
    prefix="/forecast",
    tags=["Forecast"]
)

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/summary")
def get_forecast_summary(db: Session = Depends(get_db)):
    """Generate and return forecast summary for all medicines"""
    forecast_service = ForecastService(db)
    summary = forecast_service.generate_forecast_summary()
    return summary

@router.get("/medicine/{medicine_id}")
def get_medicine_forecast(medicine_id: int, db: Session = Depends(get_db)):
    """Get forecast for a specific medicine"""
    forecast_service = ForecastService(db)
    prediction = forecast_service.predict_next_month_demand(medicine_id)
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Forecast not available for this medicine")
    
    reorder_info = forecast_service.calculate_dynamic_reorder_level(medicine_id)
    
    return {
        "prediction": prediction,
        "reorder_info": reorder_info
    }

@router.post("/update-all")
def update_all_forecasts(db: Session = Depends(get_db)):
    """Update forecasts for all medicines"""
    forecast_service = ForecastService(db)
    result = forecast_service.update_all_predictions()
    return result

@router.post("/medicine/{medicine_id}/save")
def save_medicine_prediction(medicine_id: int, db: Session = Depends(get_db)):
    """Save prediction for a specific medicine to database"""
    forecast_service = ForecastService(db)
    prediction = forecast_service.save_predictions(medicine_id)
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Failed to save prediction")
    
    return prediction

@router.get("/alerts-with-forecast")
def get_alerts_with_forecast(db: Session = Depends(get_db)):
    """Get low stock alerts with forecast information"""
    from app.services.alert_service import AlertService
    
    alert_service = AlertService(db)
    alerts = alert_service.check_low_stock_alerts()
    
    # Enhance alerts with forecast data
    forecast_service = ForecastService(db)
    enhanced_alerts = []
    
    for alert in alerts:
        medicine_id = alert.get("medicine_id")
        prediction = forecast_service.predict_next_month_demand(medicine_id)
        
        enhanced_alert = alert.copy()
        if prediction:
            enhanced_alert["forecast"] = {
                "predicted_demand": prediction["predicted_demand"],
                "prediction_type": "ML (LSTM)" if not prediction.get("is_fallback") else "Statistical"
            }
        enhanced_alerts.append(enhanced_alert)
    
    return enhanced_alerts
