from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app import schemas, crud, database, auth
from app.services.inventory_service import InventoryService
from typing import List, Optional

router = APIRouter(prefix="/inventory", tags=["Inventory"])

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

@router.get("/status")
def get_inventory_status(
    medicine_id: Optional[int] = Query(None),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get comprehensive inventory status"""
    try:
        inventory_service = InventoryService(db)
        status = inventory_service.get_inventory_status(medicine_id)
        
        if "error" in status:
            raise HTTPException(status_code=404, detail=status["error"])
        
        return status
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/expiring-soon")
def get_expiring_medicines(
    days_ahead: int = Query(30, ge=1),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get medicines expiring soon with detailed information"""
    try:
        inventory_service = InventoryService(db)
        medicines = inventory_service.get_expiring_medicines(days_ahead)
        return {"medicines": medicines}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/low-stock")
def get_low_stock_medicines(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get low stock medicines with detailed information"""
    try:
        inventory_service = InventoryService(db)
        medicines = inventory_service.get_low_stock_medicines()
        return {"medicines": medicines}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{medicine_id}/movements")
def get_stock_movements(
    medicine_id: int,
    days: int = Query(30, ge=1, le=365),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get stock movement history for a medicine"""
    try:
        inventory_service = InventoryService(db)
        movements = inventory_service.get_stock_movements(medicine_id, days)
        return {"movements": movements}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{medicine_id}/turnover")
def get_stock_turnover(
    medicine_id: int,
    days: int = Query(30, ge=1, le=365),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get stock turnover rate for a medicine"""
    try:
        inventory_service = InventoryService(db)
        turnover = inventory_service.calculate_stock_turnover(medicine_id, days)
        
        if "error" in turnover:
            raise HTTPException(status_code=404, detail=turnover["error"])
        
        return turnover
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/bulk-update")
def bulk_update_stock(
    updates: List[dict],
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Bulk update stock levels"""
    try:
        inventory_service = InventoryService(db)
        results = inventory_service.update_stock_levels(updates)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))