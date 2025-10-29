from sqlalchemy.orm import Session
from datetime import date, datetime, timedelta
from typing import List, Dict, Any
from app import models, schemas, crud
from app.services.forecast_service import ForecastService

class AlertService:
    def __init__(self, db: Session):
        self.db = db
        self.forecast_service = ForecastService(db)

    def check_low_stock_alerts(self) -> List[Dict[str, Any]]:
        """Check for low stock alerts using dynamic reorder level.

        Reorder level is calculated as: predicted_demand (lead_time window) + safety_stock.
        A low-stock alert is generated when current_stock <= reorder_level.
        """
        # Fetch all medicines with stock to evaluate against dynamic reorder level
        medicines_with_stock = crud.get_medicines_with_stock(self.db, skip=0, limit=10000)
        alerts: List[Dict[str, Any]] = []

        for medicine, stock in medicines_with_stock:
            # Use ML-based forecast service for reorder level calculation
            reorder_info = self.forecast_service.calculate_dynamic_reorder_level(medicine.medicine_id)
            if not reorder_info:
                continue

            current_stock = stock.current_stock
            reorder_level = reorder_info["reorder_level"]

            if current_stock <= reorder_level:
                # Avoid duplicate alert of same type for same medicine
                existing_alert = self.db.query(models.Alert).filter(
                    models.Alert.medicine_id == medicine.medicine_id,
                    models.Alert.alert_type == models.AlertType.low_stock
                ).first()
                if existing_alert:
                    continue

                # Get ML prediction to determine prediction type
                prediction = self.forecast_service.predict_next_month_demand(medicine.medicine_id)
                prediction_type = "ML (LSTM)" if prediction and not prediction.get("is_fallback") else "Statistical"
                
                alert_message = (
                    f"{medicine.medicine_name} stock critical: {current_stock} ≤ reorder level "
                    f"{int(reorder_level)} (predicted demand {int(reorder_info['predicted_demand'])} using {prediction_type}, "
                    f"safety stock {medicine.safety_stock})."
                )

                alert_data = schemas.AlertCreate(
                    medicine_id=medicine.medicine_id,
                    alert_type=schemas.AlertTypeEnum.low_stock,
                    alert_message=alert_message
                )

                alert = crud.create_alert(self.db, alert_data)
                alerts.append({
                    "alert_id": alert.alert_id,
                    "medicine_name": medicine.medicine_name,
                    "message": alert_message,
                    "current_stock": current_stock,
                    "reorder_level": reorder_level
                })

        return alerts

    def check_expiry_alerts(self, days_ahead: int = 30) -> List[Dict[str, Any]]:
        """Check for expiry alerts"""
        expiring_medicines = crud.get_medicines_expiring_soon(self.db, days_ahead)
        alerts = []
        
        for medicine in expiring_medicines:
            days_until_expiry = (medicine.expiry_date - date.today()).days
            
            # Check if alert already exists
            existing_alert = self.db.query(models.Alert).filter(
                models.Alert.medicine_id == medicine.medicine_id,
                models.Alert.alert_type == models.AlertType.expiry
            ).first()
            
            if not existing_alert:
                alert_message = f"{medicine.medicine_name} expires in {days_until_expiry} days. Consider immediate sales."
                
                alert_data = schemas.AlertCreate(
                    medicine_id=medicine.medicine_id,
                    alert_type=schemas.AlertTypeEnum.expiry,
                    alert_message=alert_message
                )
                
                alert = crud.create_alert(self.db, alert_data)
                alerts.append({
                    "alert_id": alert.alert_id,
                    "medicine_name": medicine.medicine_name,
                    "message": alert_message,
                    "days_until_expiry": days_until_expiry
                })
        
        return alerts

    def generate_all_alerts(self) -> Dict[str, List[Dict[str, Any]]]:
        """Generate all types of alerts"""
        return {
            "low_stock": self.check_low_stock_alerts(),
            "expiry": self.check_expiry_alerts()
        }

    def get_dashboard_alerts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get alerts for dashboard display"""
        alerts = crud.get_alerts(self.db, limit=limit)
        alert_list = []
        
        for alert in alerts:
            medicine = crud.get_medicine(self.db, alert.medicine_id)
            alert_list.append({
                "alert_id": alert.alert_id,
                "medicine_name": medicine.medicine_name if medicine else "Unknown",
                "alert_type": alert.alert_type.value,
                "alert_message": alert.alert_message,
                "alert_date": alert.alert_date
            })
        
        return alert_list
