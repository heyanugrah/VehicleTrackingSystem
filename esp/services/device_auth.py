from fastapi.security import APIKeyHeader
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db

# Import your new Device model here
from esp.models.device_model import Device

# Look for 'X-Device-Key' in the headers of incoming requests from the ESP32
device_key_scheme = APIKeyHeader(name="X-Device-Key")


async def get_current_device(api_key: str = Depends(device_key_scheme), db: Session = Depends(get_db)):
    """
    Validates the hardware API key and ensures the requester is a registered, active device.
    """
    # Query the dedicated devices table
    device = db.query(Device).filter(Device.device_key == api_key).first()

    if not device or not device.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or deactivated Device Key"
        )

    return device