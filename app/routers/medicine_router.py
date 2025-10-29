from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app import schemas, crud, database, auth
from typing import List, Optional
from datetime import date

router = APIRouter(prefix="/medicines", tags=["Medicines"])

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

@router.get("/")
def get_medicines(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    sort_by: Optional[str] = Query(None, regex="^(medicine_name|current_stock|expiry_date|unit_price)$"),
    sort_order: Optional[str] = Query("asc", regex="^(asc|desc)$"),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get paginated list of medicines with stock information (with search and sorting)"""
    try:
        skip = (page - 1) * page_size
        medicines_with_stock = crud.get_medicines_with_stock(db, skip=skip, limit=page_size)

        items = []
        for medicine, stock in medicines_with_stock:
            items.append({
                "medicine_id": medicine.medicine_id,
                "medicine_name": medicine.medicine_name,
                "batch_no": medicine.batch_no,
                "unit_price": medicine.unit_price,
                "safety_stock": medicine.safety_stock,
                "lead_time_days": medicine.lead_time_days,
                "expiry_date": medicine.expiry_date,
                "current_stock": stock.current_stock,
                "created_at": medicine.created_at,
                "last_updated": stock.last_updated
            })

        if search:
            s = search.lower()
            items = [i for i in items if s in i["medicine_name"].lower()]

        if sort_by:
            reverse = sort_order == "desc"
            items.sort(key=lambda i: i.get(sort_by), reverse=reverse)

        total_items = len(items)
        return {
            "success": True,
            "data": {
                "medicines": items,
                "pagination": {
                    "current_page": page,
                    "page_size": page_size,
                    "total_items": total_items,
                    "total_pages": max(1, (total_items + page_size - 1) // page_size),
                    "has_next": (skip + page_size) < total_items,
                    "has_previous": page > 1
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{medicine_id}", response_model=schemas.MedicineResponse)
def get_medicine(
    medicine_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific medicine details"""
    try:
        medicine = crud.get_medicine(db, medicine_id)
        if not medicine:
            raise HTTPException(status_code=404, detail="Medicine not found")
        return medicine
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/", response_model=schemas.MedicineResponse)
def create_medicine(
    medicine: schemas.MedicineCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add new medicine"""
    try:
        db_medicine = crud.create_medicine(db, medicine)
        
        # Create initial stock entry if provided via initial_stock on request body (optional compatibility)
        initial_stock = getattr(medicine, "initial_stock", 0) if hasattr(medicine, "initial_stock") else 0
        stock_data = schemas.StockCreate(medicine_id=db_medicine.medicine_id, current_stock=int(initial_stock) if initial_stock else 0)
        crud.create_stock(db, stock_data)
        
        return db_medicine
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{medicine_id}", response_model=schemas.MedicineResponse)
def update_medicine(
    medicine_id: int,
    medicine_update: schemas.MedicineUpdate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update medicine details"""
    try:
        db_medicine = crud.update_medicine(db, medicine_id, medicine_update)
        if not db_medicine:
            raise HTTPException(status_code=404, detail="Medicine not found")
        return db_medicine
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/{medicine_id}")
def partial_update_medicine(
    medicine_id: int,
    medicine_update: schemas.MedicineUpdate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Partially update medicine (PATCH)."""
    try:
        db_medicine = crud.update_medicine(db, medicine_id, medicine_update)
        if not db_medicine:
            raise HTTPException(status_code=404, detail="Medicine not found")
        updated_fields = list(medicine_update.dict(exclude_unset=True).keys())
        return {
            "success": True,
            "message": "Medicine updated successfully",
            "data": {"medicine_id": medicine_id, "updated_fields": updated_fields, **{k: getattr(db_medicine, k) for k in updated_fields}}
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{medicine_id}")
def delete_medicine(
    medicine_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete medicine"""
    try:
        db_medicine = crud.delete_medicine(db, medicine_id)
        if not db_medicine:
            raise HTTPException(status_code=404, detail="Medicine not found")
        return {"message": "Medicine deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/expiring")
def get_expiring_medicines(
    days: int = Query(30, ge=1),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get medicines expiring soon"""
    try:
        medicines = crud.get_medicines_expiring_soon(db, days)
        result = []
        
        for medicine in medicines:
            stock = crud.get_stock(db, medicine.medicine_id)
            result.append({
                "medicine_id": medicine.medicine_id,
                "medicine_name": medicine.medicine_name,
                "batch_no": medicine.batch_no,
                "current_stock": stock.current_stock if stock else 0,
                "expiry_date": medicine.expiry_date,
                "days_until_expiry": (medicine.expiry_date - date.today()).days,
                "unit_price": medicine.unit_price,
                "total_value": (stock.current_stock if stock else 0) * float(medicine.unit_price)
            })
        summary = {"total_expiring_value": sum(item["total_value"] for item in result)}
        return {"success": True, "data": {"medicines": result, "pagination": {"current_page": 1, "page_size": len(result), "total_items": len(result), "total_pages": 1}, "summary": summary}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/low-stock")
def get_low_stock_medicines(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get medicines with low stock"""
    try:
        medicines_with_stock = crud.get_low_stock_medicines(db)
        result = []
        
        for medicine, stock in medicines_with_stock:
            reorder_info = crud.calculate_reorder_level(db, medicine.medicine_id)
            result.append({
                "medicine_id": medicine.medicine_id,
                "medicine_name": medicine.medicine_name,
                "batch_no": medicine.batch_no,
                "current_stock": stock.current_stock,
                "safety_stock": medicine.safety_stock,
                "reorder_level": reorder_info["reorder_level"] if reorder_info else 0,
                "predicted_demand_7days": reorder_info["predicted_demand"] if reorder_info else 0,
                "shortage": max(0, (reorder_info["reorder_level"] - stock.current_stock)) if reorder_info else 0,
                "last_updated": stock.last_updated
            })
        summary = {
            "total_low_stock_items": len(result),
            "total_estimated_order_value": 0
        }
        return {"success": True, "data": {"low_stock_items": result, "pagination": {"current_page": 1, "page_size": len(result), "total_items": len(result), "total_pages": 1}, "summary": summary}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/expired")
def get_expired_medicines(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get expired medicines"""
    try:
        expired_medicines = crud.get_expired_medicines(db)
        result = []
        
        for medicine, stock in expired_medicines:
            result.append({
                "medicine_id": medicine.medicine_id,
                "medicine_name": medicine.medicine_name,
                "batch_no": medicine.batch_no,
                "current_stock": stock.current_stock,
                "expiry_date": medicine.expiry_date,
                "days_expired": (date.today() - medicine.expiry_date).days
            })
        
        return {"medicines": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{medicine_id}/stock")
def update_stock(
    medicine_id: int,
    stock_update: schemas.StockUpdate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update stock quantity for a medicine"""
    try:
        # Check if medicine exists
        medicine = crud.get_medicine(db, medicine_id)
        if not medicine:
            raise HTTPException(status_code=404, detail="Medicine not found")
        
        # Update stock
        db_stock = crud.update_stock(db, medicine_id, stock_update)
        if not db_stock:
            raise HTTPException(status_code=404, detail="Stock record not found")
        
        return {"message": "Stock updated successfully", "stock": db_stock}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{medicine_id}/stock/adjust")
def adjust_stock(
    medicine_id: int,
    adjustment: schemas.StockAdjustment,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Adjust stock quantity for a medicine"""
    try:
        # Check if medicine exists
        medicine = crud.get_medicine(db, medicine_id)
        if not medicine:
            raise HTTPException(status_code=404, detail="Medicine not found")
        
        # Adjust stock
        db_stock = crud.adjust_stock(db, medicine_id, adjustment.adjustment, adjustment.reason)
        if not db_stock:
            raise HTTPException(status_code=404, detail="Stock record not found")
        
        return {"message": "Stock adjusted successfully", "stock": db_stock}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))