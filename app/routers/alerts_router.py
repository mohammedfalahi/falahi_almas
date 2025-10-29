from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app import schemas, crud, database, auth
from app.services.alert_service import AlertService
from typing import List, Optional

router = APIRouter(prefix="/alerts", tags=["Alerts"])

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

@router.get("/", response_model=List[schemas.AlertResponse])
def get_alerts(
    alert_type: Optional[str] = Query(None, regex="^(low_stock|expiry)$"),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all alerts with optional filtering"""
    try:
        alerts = crud.get_alerts(db)
        
        # Apply filters
        filtered_alerts = []
        for alert in alerts:
            if alert_type and alert.alert_type.value != alert_type:
                continue
            
            filtered_alerts.append(alert)
        
        return filtered_alerts
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{alert_id}", response_model=schemas.AlertResponse)
def get_alert(
    alert_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific alert details"""
    try:
        alert = crud.get_alert(db, alert_id)
        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        return alert
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{alert_id}")
def delete_alert(
    alert_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an alert"""
    try:
        db_alert = crud.delete_alert(db, alert_id)
        if not db_alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        return {"message": "Alert deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{alert_id}/action")
def take_alert_action(
    alert_id: int,
    action: str = Query(..., regex="^(reorder|recall|dispose|ignore)$"),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Take action on an alert"""
    try:
        alert = crud.get_alert(db, alert_id)
        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        medicine = crud.get_medicine(db, alert.medicine_id)
        if not medicine:
            raise HTTPException(status_code=404, detail="Medicine not found")
        
        # Handle different actions
        if action == "reorder":
            reorder_info = crud.calculate_reorder_level(db, medicine.medicine_id)
            return {
                "message": f"Reorder initiated for {medicine.medicine_name}",
                "action": "reorder",
                "medicine_id": medicine.medicine_id,
                "suggested_quantity": reorder_info["reorder_level"] if reorder_info else 0
            }
        elif action == "recall":
            return {
                "message": f"Recall process initiated for {medicine.medicine_name}",
                "action": "recall",
                "medicine_id": medicine.medicine_id
            }
        elif action == "dispose":
            return {
                "message": f"Disposal process initiated for {medicine.medicine_name}",
                "action": "dispose",
                "medicine_id": medicine.medicine_id
            }
        elif action == "ignore":
            crud.delete_alert(db, alert_id)
            return {
                "message": f"Alert for {medicine.medicine_name} ignored",
                "action": "ignore",
                "medicine_id": medicine.medicine_id
            }
        else:
            raise HTTPException(status_code=400, detail="Invalid action")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate")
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