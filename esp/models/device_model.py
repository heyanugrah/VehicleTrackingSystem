from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.sql import func
from database import Base

# NEW: Dedicated hardware table
class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True, index=True)
    mac_address = Column(String(50), unique=True, index=True)
    device_key = Column(String(255))
    owner_id = Column(Integer, ForeignKey("registered_users.id"), nullable=True) # Links to human
    is_active = Column(Boolean, default=True)


# NEW class for GPS tracking
class TrackingData(Base):
    __tablename__ = "vehicle_tracking_data"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), index=True)
    latitude = Column(Float(10), nullable=False)
    longitude = Column(Float, nullable=False)
    speed = Column(Float, default=0.0)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

# claim with macadress
class ClaimRequest(BaseModel):
    mac_address: str