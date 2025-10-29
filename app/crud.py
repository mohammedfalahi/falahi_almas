from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from datetime import date, datetime, timedelta
from typing import List, Optional, Dict, Any
from app import models, schemas, auth
import traceback

# User CRUD operations
def create_user(db: Session, user: schemas.UserCreate):
    try:
        print(f"Starting user creation for: {user.email}")
        
        # Hash password
        hashed_pw = auth.hash_password(user.password)
        print(f"Password hashed successfully")
        
        # Create user object
        db_user = models.User(
            username=user.username,
            email=user.email,
            hashed_password=hashed_pw
        )
        print(f"User object created")
        
        # Add to session
        db.add(db_user)
        print(f"User added to session")
        
        # Commit
        db.commit()
        print(f"Changes committed")
        
        # Refresh
        db.refresh(db_user)
        print(f"User refreshed, ID: {db_user.id}")
        
        # Create token
        access_token = auth.create_access_token(data={"sub": db_user.email})
        print(f"Token created")
        
        # Return dict
        return {
            "id": db_user.id,
            "username": db_user.username,
            "email": db_user.email,
            "access_token": access_token,
            "token_type": "bearer"
        }
    except Exception as e:
        db.rollback()
        print(f"Error in create_user: {type(e).__name__}: {str(e)}")
        print(traceback.format_exc())
        raise
    
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

# Medicine CRUD operations
def create_medicine(db: Session, medicine: schemas.MedicineCreate):
    db_medicine = models.Medicine(**medicine.dict())
    db.add(db_medicine)
    db.commit()
    db.refresh(db_medicine)
    return db_medicine

def get_medicine(db: Session, medicine_id: int):
    return db.query(models.Medicine).filter(models.Medicine.medicine_id == medicine_id).first()

def get_medicines(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Medicine).offset(skip).limit(limit).all()

def get_medicines_with_stock(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Medicine, models.Stock).join(
        models.Stock, models.Medicine.medicine_id == models.Stock.medicine_id
    ).offset(skip).limit(limit).all()

def update_medicine(db: Session, medicine_id: int, medicine_update: schemas.MedicineUpdate):
    db_medicine = get_medicine(db, medicine_id)
    if not db_medicine:
        return None
    
    update_data = medicine_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_medicine, field, value)
    
    db.commit()
    db.refresh(db_medicine)
    return db_medicine

def delete_medicine(db: Session, medicine_id: int):
    db_medicine = get_medicine(db, medicine_id)
    if db_medicine:
        db.delete(db_medicine)
        db.commit()
    return db_medicine

def get_medicines_expiring_soon(db: Session, days_ahead: int = 30):
    """Get medicines expiring within specified days"""
    expiry_date = date.today() + timedelta(days=days_ahead)
    return db.query(models.Medicine).filter(
        models.Medicine.expiry_date <= expiry_date
    ).all()

def get_low_stock_medicines(db: Session):
    """Get medicines with stock below safety stock level"""
    return db.query(models.Medicine, models.Stock).join(
        models.Stock, models.Medicine.medicine_id == models.Stock.medicine_id
    ).filter(models.Stock.current_stock <= models.Medicine.safety_stock).all()

def get_expired_medicines(db: Session):
    """Get medicines that have expired"""
    today = date.today()
    return db.query(models.Medicine, models.Stock).join(
        models.Stock, models.Medicine.medicine_id == models.Stock.medicine_id
    ).filter(models.Medicine.expiry_date < today).all()

# Stock CRUD operations
def create_stock(db: Session, stock: schemas.StockCreate):
    db_stock = models.Stock(**stock.dict())
    db.add(db_stock)
    db.commit()
    db.refresh(db_stock)
    return db_stock

def get_stock(db: Session, medicine_id: int):
    return db.query(models.Stock).filter(models.Stock.medicine_id == medicine_id).first()

def update_stock(db: Session, medicine_id: int, stock_update: schemas.StockUpdate):
    db_stock = get_stock(db, medicine_id)
    if not db_stock:
        return None
    
    db_stock.current_stock = stock_update.current_stock
    db_stock.last_updated = datetime.utcnow()
    
    db.commit()
    db.refresh(db_stock)
    return db_stock

def adjust_stock(db: Session, medicine_id: int, adjustment: int, reason: str = "Manual adjustment"):
    """Adjust stock quantity (positive for addition, negative for reduction)"""
    db_stock = get_stock(db, medicine_id)
    if not db_stock:
        return None
    
    db_stock.current_stock += adjustment
    db_stock.last_updated = datetime.utcnow()
    
    db.commit()
    db.refresh(db_stock)
    return db_stock

# Alert CRUD operations
def create_alert(db: Session, alert: schemas.AlertCreate):
    db_alert = models.Alert(**alert.dict())
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert

def get_alerts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Alert).offset(skip).limit(limit).all()

def get_alert(db: Session, alert_id: int):
    return db.query(models.Alert).filter(models.Alert.alert_id == alert_id).first()

def delete_alert(db: Session, alert_id: int):
    """Delete an alert"""
    db_alert = get_alert(db, alert_id)
    if db_alert:
        db.delete(db_alert)
        db.commit()
    return db_alert

# Sales Data CRUD operations
def create_sales_data(db: Session, sales: schemas.SalesDataCreate):
    db_sales = models.SalesData(**sales.dict())
    db.add(db_sales)
    db.commit()
    db.refresh(db_sales)
    return db_sales

def get_sales_data(db: Session, medicine_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.SalesData).filter(
        models.SalesData.medicine_id == medicine_id
    ).offset(skip).limit(limit).all()

def get_sales_data_by_date_range(db: Session, start_date: date, end_date: date):
    """Get sales data within a date range"""
    return db.query(models.SalesData).filter(
        models.SalesData.sales_date >= start_date,
        models.SalesData.sales_date <= end_date
    ).all()

def get_average_daily_usage(db: Session, medicine_id: int, days: int = 30):
    """Calculate average daily usage for a medicine"""
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    sales_data = db.query(models.SalesData).filter(
        models.SalesData.medicine_id == medicine_id,
        models.SalesData.sales_date >= start_date,
        models.SalesData.sales_date <= end_date
    ).all()
    
    if not sales_data:
        return 0
    
    total_quantity = sum(sale.quantity_sold for sale in sales_data)
    return total_quantity / days

# Prediction CRUD operations
def create_prediction(db: Session, prediction: schemas.PredictionCreate):
    db_prediction = models.Prediction(**prediction.dict())
    db.add(db_prediction)
    db.commit()
    db.refresh(db_prediction)
    return db_prediction

def get_latest_prediction(db: Session, medicine_id: int):
    """Get the latest prediction for a medicine"""
    return db.query(models.Prediction).filter(
        models.Prediction.medicine_id == medicine_id
    ).order_by(models.Prediction.prediction_date.desc()).first()

def get_all_predictions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Prediction).offset(skip).limit(limit).all()

def get_predictions_by_date_range(db: Session, start_date: date, end_date: date):
    """Get predictions within a date range"""
    return db.query(models.Prediction).filter(
        models.Prediction.prediction_date >= start_date,
        models.Prediction.prediction_date <= end_date
    ).all()

# Dashboard summary functions
def get_dashboard_summary(db: Session):
    """Get summary data for dashboard cards"""
    total_medicines = db.query(models.Medicine).count()
    
    # Count expiring soon (within 30 days)
    expiry_date = date.today() + timedelta(days=30)
    expiring_soon = db.query(models.Medicine).filter(
        models.Medicine.expiry_date <= expiry_date
    ).count()
    
    # Count low stock items
    low_stock_count = db.query(models.Medicine, models.Stock).join(
        models.Stock, models.Medicine.medicine_id == models.Stock.medicine_id
    ).filter(models.Stock.current_stock <= models.Medicine.safety_stock).count()
    
    # Count expired medicines
    expired_count = db.query(models.Medicine).filter(
        models.Medicine.expiry_date < date.today()
    ).count()
    
    return {
        "total_medicines": total_medicines,
        "expiring_soon": expiring_soon,
        "low_stock_items": low_stock_count,
        "expired_items": expired_count
    }

# Reorder calculation functions
def calculate_reorder_level(db: Session, medicine_id: int):
    """Calculate AI-based reorder level for a medicine"""
    medicine = get_medicine(db, medicine_id)
    if not medicine:
        return None
    
    # Get average daily usage
    avg_daily_usage = get_average_daily_usage(db, medicine_id)
    
    # Calculate predicted demand for lead time period
    predicted_demand = avg_daily_usage * medicine.lead_time_days
    
    # Add safety stock
    reorder_level = predicted_demand + medicine.safety_stock
    
    return {
        "medicine_id": medicine_id,
        "current_stock": get_stock(db, medicine_id).current_stock if get_stock(db, medicine_id) else 0,
        "average_daily_usage": avg_daily_usage,
        "predicted_demand": predicted_demand,
        "safety_stock": medicine.safety_stock,
        "reorder_level": reorder_level,
        "needs_reorder": get_stock(db, medicine_id).current_stock <= reorder_level if get_stock(db, medicine_id) else True
    }

def get_reorder_recommendations(db: Session):
    """Get list of medicines that need reordering"""
    medicines = get_medicines(db)
    recommendations = []
    
    for medicine in medicines:
        reorder_info = calculate_reorder_level(db, medicine.medicine_id)
        if reorder_info and reorder_info["needs_reorder"]:
            recommendations.append(reorder_info)
    
    return recommendations