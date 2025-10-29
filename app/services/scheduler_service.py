"""
Scheduler service for periodic forecast updates and alert generation
"""
from datetime import datetime, time
import schedule
import threading
from sqlalchemy.orm import Session
from app import database
from app.services.forecast_service import ForecastService
from app.services.alert_service import AlertService

class ForecastScheduler:
    def __init__(self):
        self.running = False
        self.thread = None
    
    def update_forecasts(self):
        """Update forecasts for all medicines"""
        print(f"[{datetime.now()}] Updating forecasts for all medicines...")
        db = database.SessionLocal()
        try:
            forecast_service = ForecastService(db)
            result = forecast_service.update_all_predictions()
            print(f"[{datetime.now()}] Updated {result['updated_count']} forecasts")
        except Exception as e:
            print(f"[{datetime.now()}] Error updating forecasts: {e}")
        finally:
            db.close()
    
    def generate_alerts(self):
        """Generate alerts for all medicines"""
        print(f"[{datetime.now()}] Generating alerts...")
        db = database.SessionLocal()
        try:
            alert_service = AlertService(db)
            alerts = alert_service.generate_all_alerts()
            print(f"[{datetime.now()}] Generated {len(alerts['low_stock'])} low stock alerts and {len(alerts['expiry'])} expiry alerts")
        except Exception as e:
            print(f"[{datetime.now()}] Error generating alerts: {e}")
        finally:
            db.close()
    
    def run_scheduler(self):
        """Run the scheduler in a separate thread"""
        # Schedule forecast updates daily at 2 AM
        schedule.every().day.at("02:00").do(self.update_forecasts)
        
        # Schedule alert generation daily at 8 AM
        schedule.every().day.at("08:00").do(self.generate_alerts)
        
        # Schedule forecast updates every 6 hours during business hours
        schedule.every(6).hours.do(self.update_forecasts)
        
        while self.running:
            schedule.run_pending()
            import time
            time.sleep(60)  # Check every minute
    
    def start(self):
        """Start the scheduler"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self.run_scheduler, daemon=True)
            self.thread.start()
            print("[Scheduler] Started forecast scheduler service")
    
    def stop(self):
        """Stop the scheduler"""
        self.running = False
        if self.thread:
            self.thread.join()
        print("[Scheduler] Stopped forecast scheduler service")

# Global scheduler instance
scheduler = ForecastScheduler()
