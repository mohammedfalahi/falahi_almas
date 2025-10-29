from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app import schemas, crud, database, auth
from app.services.reorder_service import ReorderService
from typing import List, Optional
from datetime import date, timedelta

router = APIRouter(prefix="/sales", tags=["Sales"])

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

@router.post("/", response_model=schemas.SalesDataResponse)
def create_sales_record(
    sales: schemas.SalesDataCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Record a new sale"""
    try:
        # Check if medicine exists
        medicine = crud.get_medicine(db, sales.medicine_id)
        if not medicine:
            raise HTTPException(status_code=404, detail="Medicine not found")
        
        # Check stock availability
        stock = crud.get_stock(db, sales.medicine_id)
        if not stock or stock.current_stock < sales.quantity_sold:
            raise HTTPException(status_code=400, detail="Insufficient stock")
        
        # Create sales record
        db_sales = crud.create_sales_data(db, sales)
        
        # Update stock (reduce by quantity sold)
        new_stock = stock.current_stock - sales.quantity_sold
        stock_update = schemas.StockUpdate(current_stock=new_stock)
        crud.update_stock(db, sales.medicine_id, stock_update)
        
        return db_sales
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/medicine/{medicine_id}", response_model=List[schemas.SalesDataResponse])
def get_medicine_sales(
    medicine_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get sales history for a specific medicine"""
    try:
        skip = (page - 1) * limit
        
        if start_date and end_date:
            sales_data = crud.get_sales_data_by_date_range(db, start_date, end_date)
            # Filter by medicine_id
            sales_data = [sale for sale in sales_data if sale.medicine_id == medicine_id]
            # Apply pagination
            sales_data = sales_data[skip:skip + limit]
        else:
            sales_data = crud.get_sales_data(db, medicine_id, skip=skip, limit=limit)
        
        return sales_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/reorder-recommendations")
def get_reorder_recommendations(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI-based reorder recommendations"""
    try:
        reorder_service = ReorderService(db)
        recommendations = reorder_service.get_reorder_recommendations()
        
        return {"recommendations": recommendations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/reorder-report")
def get_reorder_report(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get comprehensive reorder report"""
    try:
        reorder_service = ReorderService(db)
        report = reorder_service.generate_reorder_report()
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validate-reorder")
def validate_reorder_decision(
    medicine_id: int,
    order_quantity: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Validate a reorder decision"""
    try:
        reorder_service = ReorderService(db)
        validation = reorder_service.validate_reorder_decision(medicine_id, order_quantity)
        return validation
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/predictions", response_model=List[schemas.PredictionResponse])
def get_demand_predictions(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get demand predictions for all medicines"""
    try:
        skip = (page - 1) * limit
        predictions = crud.get_all_predictions(db, skip=skip, limit=limit)
        return predictions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predictions", response_model=schemas.PredictionResponse)
def create_prediction(
    prediction: schemas.PredictionCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new demand prediction"""
    try:
        # Check if medicine exists
        medicine = crud.get_medicine(db, prediction.medicine_id)
        if not medicine:
            raise HTTPException(status_code=404, detail="Medicine not found")
        
        db_prediction = crud.create_prediction(db, prediction)
        return db_prediction
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/daily-usage")
def get_daily_usage_analytics(
    medicine_id: int,
    days: int = Query(30, ge=1, le=365),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get daily usage analytics for a medicine"""
    try:
        avg_daily_usage = crud.get_average_daily_usage(db, medicine_id, days)
        
        # Get recent sales data
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        sales_data = crud.get_sales_data_by_date_range(db, start_date, end_date)
        
        medicine_sales = [sale for sale in sales_data if sale.medicine_id == medicine_id]
        
        return {
            "medicine_id": medicine_id,
            "period_days": days,
            "average_daily_usage": avg_daily_usage,
            "total_quantity_sold": sum(sale.quantity_sold for sale in medicine_sales),
            "sales_count": len(medicine_sales)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))