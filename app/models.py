from sqlalchemy import Column, Integer, String, DECIMAL, Date, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base
import enum

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    # Map to existing DB column name 'password' to avoid migration errors
    hashed_password = Column("password", String(255), nullable=False)


class Medicine(Base):
    __tablename__ = "medicines"
    
    medicine_id = Column(Integer, primary_key=True, index=True)
    medicine_name = Column(String(100), nullable=False)
    batch_no = Column(String(100), nullable=False)
    unit_price = Column(DECIMAL(10, 2), nullable=False)
    safety_stock = Column(Integer, nullable=False)
    lead_time_days = Column(Integer, nullable=False)
    expiry_date = Column(Date, nullable=False)
    initial_stock = Column(Integer, default=0, nullable=False)  # ✅ Added this line
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    
    stock = relationship("Stock", back_populates="medicine", uselist=False)
    sales = relationship("SalesData", back_populates="medicine")
    predictions = relationship("Prediction", back_populates="medicine")
    alerts = relationship("Alert", back_populates="medicine")


class Stock(Base):
    __tablename__ = "stock"
    
    stock_id = Column(Integer, primary_key=True, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.medicine_id"), unique=True, nullable=False)
    current_stock = Column(Integer, nullable=False, default=0)
    last_updated = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    
    medicine = relationship("Medicine", back_populates="stock")


class SalesData(Base):
    __tablename__ = "sales_data"
    
    sales_id = Column(Integer, primary_key=True, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.medicine_id"), nullable=False)
    quantity_sold = Column(Integer, nullable=False)
    sales_date = Column(Date, nullable=False)
    
    medicine = relationship("Medicine", back_populates="sales")


class Prediction(Base):
    __tablename__ = "predictions"
    
    prediction_id = Column(Integer, primary_key=True, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.medicine_id"), nullable=False)
    predicted_demand = Column(Integer, nullable=False)
    reorder_level = Column(Integer, nullable=False)
    prediction_date = Column(Date, default=lambda: datetime.now(timezone.utc), nullable=False)
    
    medicine = relationship("Medicine", back_populates="predictions")


class AlertType(enum.Enum):
    low_stock = "low_stock"
    expiry = "expiry"


class Alert(Base):
    __tablename__ = "alerts"
    
    alert_id = Column(Integer, primary_key=True, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.medicine_id"), nullable=False)
    alert_type = Column(Enum(AlertType), nullable=False)
    alert_message = Column(String(255), nullable=False)
    alert_date = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    
    medicine = relationship("Medicine", back_populates="alerts")
