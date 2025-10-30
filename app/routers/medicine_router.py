from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app import schemas, crud, database
from typing import List, Optional
from datetime import date

router = APIRouter(prefix="/medicines", tags=["Medicines"])

# ==================================================
# ✅ TEMP: Disable authentication for local testing
# ==================================================
def get_current_user():
    """Bypass authentication during local testing"""
    return {"id": 1, "username": "test_user", "email": "test@example.com"}


# ==================================================
# DB session dependency
# ==================================================
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ==================================================
# Routes
# ==================================================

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
