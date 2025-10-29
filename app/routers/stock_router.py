from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app import schemas, crud, database, auth
from typing import Optional

router = APIRouter(prefix="/stock", tags=["Stock"])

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


@router.get("")
def get_all_stock(
    low_stock_only: Optional[bool] = Query(False),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        # For now fetch all and filter in-memory (DB-level optimization later)
        items = []
        for medicine, stock in crud.get_medicines_with_stock(db, skip=0, limit=10000):
            reorder = crud.calculate_reorder_level(db, medicine.medicine_id)
            record = {
                "stock_id": stock.stock_id,
                "medicine_id": medicine.medicine_id,
                "medicine_name": medicine.medicine_name,
                "batch_no": medicine.batch_no,
                "current_stock": stock.current_stock,
                "safety_stock": medicine.safety_stock,
                "is_low_stock": stock.current_stock <= medicine.safety_stock,
                "stock_status": "critical" if stock.current_stock <= medicine.safety_stock else "ok",
                "reorder_level": reorder["reorder_level"] if reorder else 0,
                "last_updated": stock.last_updated,
            }
            items.append(record)

        if low_stock_only:
            items = [i for i in items if i["is_low_stock"]]

        total = len(items)
        skip = (page - 1) * page_size
        page_items = items[skip: skip + page_size]
        return {
            "success": True,
            "data": {
                "stock_items": page_items,
                "pagination": {
                    "current_page": page,
                    "page_size": page_size,
                    "total_items": total,
                    "total_pages": max(1, (total + page_size - 1) // page_size),
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/medicine/{medicine_id}")
def get_stock_by_medicine(
    medicine_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        stock = crud.get_stock(db, medicine_id)
        medicine = crud.get_medicine(db, medicine_id)
        if not stock or not medicine:
            raise HTTPException(status_code=404, detail="Stock not found")
        history = []  # placeholder for last 7-day stock history
        return {
            "success": True,
            "data": {
                "stock_id": stock.stock_id,
                "medicine_id": medicine_id,
                "medicine_name": medicine.medicine_name,
                "batch_no": medicine.batch_no,
                "current_stock": stock.current_stock,
                "safety_stock": medicine.safety_stock,
                "is_low_stock": stock.current_stock <= medicine.safety_stock,
                "last_updated": stock.last_updated,
                "stock_history_7days": history,
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{medicine_id}")
def update_stock_quantity(
    medicine_id: int,
    body: dict,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        quantity = int(body.get("quantity", 0))
        operation = body.get("operation", "set")
        if operation not in ("add", "subtract", "set"):
            raise HTTPException(status_code=400, detail="Invalid operation")

        stock = crud.get_stock(db, medicine_id)
        if not stock:
            raise HTTPException(status_code=404, detail="Stock record not found")

        previous_stock = stock.current_stock
        if operation == "set":
            new_stock = quantity
        elif operation == "add":
            new_stock = previous_stock + quantity
        else:
            new_stock = previous_stock - quantity
            if new_stock < 0:
                raise HTTPException(status_code=400, detail=f"Operation 'subtract' would result in negative stock. Current: {previous_stock}, Requested: {quantity}")

        updated = crud.update_stock(db, medicine_id, schemas.StockUpdate(current_stock=new_stock))
        return {
            "success": True,
            "message": "Stock updated successfully",
            "data": {
                "stock_id": updated.stock_id,
                "medicine_id": medicine_id,
                "medicine_name": crud.get_medicine(db, medicine_id).medicine_name,
                "previous_stock": previous_stock,
                "new_stock": updated.current_stock,
                "operation": operation,
                "quantity_changed": quantity,
                "last_updated": updated.last_updated,
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/low-stock")
def get_low_stock(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        recs = crud.get_reorder_recommendations(db)
        total = len(recs)
        skip = (page - 1) * page_size
        page_items = recs[skip: skip + page_size]
        enriched = []
        for info in page_items:
            med = crud.get_medicine(db, info["medicine_id"]) or None
            enriched.append({
                **info,
                "medicine_name": med.medicine_name if med else "",
                "unit_price": float(med.unit_price) if med else 0.0,
                "estimated_order_value": float(med.unit_price) * max(0, info["reorder_level"] - info["current_stock"]) if med else 0.0,
            })
        summary = {
            "total_low_stock_items": total,
            "total_estimated_order_value": sum(i["estimated_order_value"] for i in enriched),
        }
        return {
            "success": True,
            "data": {
                "low_stock_items": enriched,
                "pagination": {
                    "current_page": page,
                    "page_size": page_size,
                    "total_items": total,
                    "total_pages": max(1, (total + page_size - 1) // page_size),
                },
                "summary": summary,
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


