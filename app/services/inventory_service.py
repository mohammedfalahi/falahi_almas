from sqlalchemy.orm import Session
from datetime import date, timedelta
from typing import List, Dict, Any, Optional
from app import models, schemas, crud

class InventoryService:
    def __init__(self, db: Session):
        self.db = db

    def get_inventory_status(self, medicine_id: Optional[int] = None) -> Dict[str, Any]:
        """Get comprehensive inventory status"""
        if medicine_id:
            medicines = [crud.get_medicine(self.db, medicine_id)]
            if not medicines[0]:
                return {"error": "Medicine not found"}
        else:
            medicines = crud.get_medicines(self.db)
        
        inventory_items = []
        low_stock_count = 0
        expiring_soon_count = 0
        expired_count = 0
        
        for medicine in medicines:
            stock = crud.get_stock(self.db, medicine.medicine_id)
            if not stock:
                continue
            
            days_until_expiry = (medicine.expiry_date - date.today()).days
            
            # Determine stock status
            if medicine.expiry_date < date.today():
                stock_status = "expired"
                expired_count += 1
            elif days_until_expiry <= 30:
                stock_status = "expiring_soon"
                expiring_soon_count += 1
            elif stock.current_stock <= medicine.safety_stock:
                stock_status = "low_stock"
                low_stock_count += 1
            else:
                stock_status = "normal"
            
            # Check if needs reorder
            reorder_info = crud.calculate_reorder_level(self.db, medicine.medicine_id)
            needs_reorder = reorder_info["needs_reorder"] if reorder_info else False
            
            inventory_items.append({
                "medicine_id": medicine.medicine_id,
                "medicine_name": medicine.medicine_name,
                "current_stock": stock.current_stock,
                "safety_stock": medicine.safety_stock,
                "expiry_date": medicine.expiry_date,
                "days_until_expiry": days_until_expiry,
                "stock_status": stock_status,
                "needs_reorder": needs_reorder,
                "category": getattr(medicine, 'category', None)
            })
        
        return {
            "inventory": inventory_items,
            "total_items": len(inventory_items),
            "low_stock_count": low_stock_count,
            "expiring_soon_count": expiring_soon_count,
            "expired_count": expired_count
        }

    def get_stock_movements(self, medicine_id: int, days: int = 30) -> List[Dict[str, Any]]:
        """Get stock movement history for a medicine"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        
        sales_data = crud.get_sales_data_by_date_range(self.db, start_date, end_date)
        movements = []
        
        for sale in sales_data:
            if sale.medicine_id == medicine_id:
                movements.append({
                    "date": sale.sales_date,
                    "type": "sale",
                    "quantity": -sale.quantity_sold,
                    "description": f"Sold {sale.quantity_sold} units"
                })
        
        return sorted(movements, key=lambda x: x["date"], reverse=True)

    def calculate_stock_turnover(self, medicine_id: int, days: int = 30) -> Dict[str, Any]:
        """Calculate stock turnover rate"""
        medicine = crud.get_medicine(self.db, medicine_id)
        stock = crud.get_stock(self.db, medicine_id)
        
        if not medicine or not stock:
            return {"error": "Medicine or stock not found"}
        
        avg_daily_usage = crud.get_average_daily_usage(self.db, medicine_id, days)
        turnover_rate = avg_daily_usage / stock.current_stock if stock.current_stock > 0 else 0
        
        return {
            "medicine_id": medicine_id,
            "medicine_name": medicine.medicine_name,
            "current_stock": stock.current_stock,
            "average_daily_usage": avg_daily_usage,
            "turnover_rate": turnover_rate,
            "days_of_stock": stock.current_stock / avg_daily_usage if avg_daily_usage > 0 else 0
        }

    def get_expiring_medicines(self, days_ahead: int = 30) -> List[Dict[str, Any]]:
        """Get medicines expiring soon with details"""
        expiring_medicines = crud.get_medicines_expiring_soon(self.db, days_ahead)
        result = []
        
        for medicine in expiring_medicines:
            stock = crud.get_stock(self.db, medicine.medicine_id)
            days_until_expiry = (medicine.expiry_date - date.today()).days
            
            result.append({
                "medicine_id": medicine.medicine_id,
                "medicine_name": medicine.medicine_name,
                "batch_no": medicine.batch_no,
                "current_stock": stock.current_stock if stock else 0,
                "expiry_date": medicine.expiry_date,
                "days_until_expiry": days_until_expiry,
                "category": getattr(medicine, 'category', None)
            })
        
        return sorted(result, key=lambda x: x["days_until_expiry"])

    def get_low_stock_medicines(self) -> List[Dict[str, Any]]:
        """Get low stock medicines with details"""
        low_stock_medicines = crud.get_low_stock_medicines(self.db)
        result = []
        
        for medicine, stock in low_stock_medicines:
            reorder_info = crud.calculate_reorder_level(self.db, medicine.medicine_id)
            
            result.append({
                "medicine_id": medicine.medicine_id,
                "medicine_name": medicine.medicine_name,
                "batch_no": medicine.batch_no,
                "current_stock": stock.current_stock,
                "safety_stock": medicine.safety_stock,
                "reorder_level": reorder_info["reorder_level"] if reorder_info else 0,
                "suggested_order_quantity": max(0, reorder_info["reorder_level"] - stock.current_stock) if reorder_info else 0,
                "category": getattr(medicine, 'category', None)
            })
        
        return sorted(result, key=lambda x: x["current_stock"])

    def update_stock_levels(self, updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Bulk update stock levels"""
        results = []
        
        for update in updates:
            medicine_id = update.get("medicine_id")
            new_stock = update.get("current_stock")
            reason = update.get("reason", "Manual update")
            
            if not medicine_id or new_stock is None:
                results.append({"error": "Invalid update data"})
                continue
            
            stock_update = schemas.StockUpdate(current_stock=new_stock)
            updated_stock = crud.update_stock(self.db, medicine_id, stock_update)
            
            if updated_stock:
                results.append({
                    "medicine_id": medicine_id,
                    "current_stock": updated_stock.current_stock,
                    "last_updated": updated_stock.last_updated,
                    "status": "success"
                })
            else:
                results.append({"error": "Failed to update stock"})
        
        return results
