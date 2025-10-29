from sqlalchemy.orm import Session
from datetime import date, timedelta
from typing import List, Dict, Any, Optional
from app import models, schemas, crud

class ReorderService:
    def __init__(self, db: Session):
        self.db = db

    def calculate_ai_reorder_level(self, medicine_id: int) -> Dict[str, Any]:
        """Calculate AI-based reorder level"""
        reorder_info = crud.calculate_reorder_level(self.db, medicine_id)
        
        if not reorder_info:
            return {"error": "Medicine not found"}
        
        medicine = crud.get_medicine(self.db, medicine_id)
        stock = crud.get_stock(self.db, medicine_id)
        
        # Calculate suggested order quantity
        suggested_quantity = max(0, reorder_info["reorder_level"] - stock.current_stock)
        
        # Add buffer for lead time
        lead_time_buffer = reorder_info["average_daily_usage"] * medicine.lead_time_days
        
        return {
            "medicine_id": medicine_id,
            "medicine_name": medicine.medicine_name,
            "current_stock": stock.current_stock,
            "average_daily_usage": reorder_info["average_daily_usage"],
            "predicted_demand": reorder_info["predicted_demand"],
            "safety_stock": medicine.safety_stock,
            "reorder_level": reorder_info["reorder_level"],
            "suggested_order_quantity": suggested_quantity + lead_time_buffer,
            "needs_reorder": reorder_info["needs_reorder"],
            "lead_time_days": medicine.lead_time_days
        }

    def get_reorder_recommendations(self) -> List[Dict[str, Any]]:
        """Get all reorder recommendations"""
        recommendations = crud.get_reorder_recommendations(self.db)
        detailed_recommendations = []
        
        for rec in recommendations:
            medicine = crud.get_medicine(self.db, rec["medicine_id"])
            detailed_rec = self.calculate_ai_reorder_level(rec["medicine_id"])
            detailed_recommendations.append(detailed_rec)
        
        return detailed_recommendations

    def prioritize_reorder_items(self, recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Prioritize reorder items based on urgency"""
        def calculate_priority_score(item):
            score = 0
            
            # Stock level urgency
            if item["current_stock"] <= 0:
                score += 100  # Critical
            elif item["current_stock"] <= item["safety_stock"] * 0.5:
                score += 80   # High
            elif item["current_stock"] <= item["safety_stock"]:
                score += 60   # Medium
            
            # Usage rate urgency
            if item["average_daily_usage"] > 0:
                days_remaining = item["current_stock"] / item["average_daily_usage"]
                if days_remaining <= 3:
                    score += 50
                elif days_remaining <= 7:
                    score += 30
                elif days_remaining <= 14:
                    score += 10
            
            # Lead time consideration
            if item["lead_time_days"] > 14:
                score += 20  # Longer lead time needs earlier ordering
            
            return score
        
        # Sort by priority score (descending)
        prioritized = sorted(recommendations, key=calculate_priority_score, reverse=True)
        
        # Add priority level
        for i, item in enumerate(prioritized):
            if i < len(prioritized) * 0.2:  # Top 20%
                item["priority"] = "urgent"
            elif i < len(prioritized) * 0.5:  # Next 30%
                item["priority"] = "high"
            elif i < len(prioritized) * 0.8:  # Next 30%
                item["priority"] = "medium"
            else:  # Bottom 20%
                item["priority"] = "low"
        
        return prioritized

    def generate_reorder_report(self) -> Dict[str, Any]:
        """Generate comprehensive reorder report"""
        recommendations = self.get_reorder_recommendations()
        prioritized_recommendations = self.prioritize_reorder_items(recommendations)
        
        # Calculate totals
        total_items_needing_reorder = len(recommendations)
        urgent_items = len([r for r in prioritized_recommendations if r.get("priority") == "urgent"])
        high_priority_items = len([r for r in prioritized_recommendations if r.get("priority") == "high"])
        
        # Calculate estimated costs
        total_estimated_cost = 0
        for rec in recommendations:
            medicine = crud.get_medicine(self.db, rec["medicine_id"])
            if medicine:
                total_estimated_cost += rec["suggested_order_quantity"] * float(medicine.unit_price)
        
        return {
            "report_date": date.today(),
            "total_items_needing_reorder": total_items_needing_reorder,
            "urgent_items": urgent_items,
            "high_priority_items": high_priority_items,
            "total_estimated_cost": total_estimated_cost,
            "recommendations": prioritized_recommendations
        }

    def validate_reorder_decision(self, medicine_id: int, order_quantity: int) -> Dict[str, Any]:
        """Validate a reorder decision"""
        reorder_info = self.calculate_ai_reorder_level(medicine_id)
        
        if not reorder_info or "error" in reorder_info:
            return {"valid": False, "error": "Invalid medicine ID"}
        
        suggested_quantity = reorder_info["suggested_order_quantity"]
        
        # Validation rules
        validation_result = {
            "valid": True,
            "warnings": [],
            "recommendations": []
        }
        
        if order_quantity <= 0:
            validation_result["valid"] = False
            validation_result["error"] = "Order quantity must be positive"
            return validation_result
        
        if order_quantity < suggested_quantity * 0.5:
            validation_result["warnings"].append("Order quantity is significantly lower than recommended")
        
        if order_quantity > suggested_quantity * 2:
            validation_result["warnings"].append("Order quantity is significantly higher than recommended")
        
        if reorder_info["current_stock"] > reorder_info["safety_stock"]:
            validation_result["warnings"].append("Current stock is above safety stock level")
        
        if order_quantity > 0:
            validation_result["recommendations"].append(f"Consider ordering {suggested_quantity} units based on AI prediction")
        
        return validation_result
