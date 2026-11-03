import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from esp.models import device_model
from esp.schemas.schema import ProvisionRequest, GPSPayload
from esp.services.device_auth import get_current_device
from esp.models.device_model import TrackingData, Device
from ui.services.websocket_service import manager

# This is the master password flashed to all your ESP32s
FLEET_SECRET = "esp_secret-123"
router = APIRouter(prefix="/device", tags=["Hardware Devices"])


@router.post("/provision")
def provision_device(request: ProvisionRequest, db: Session = Depends(get_db)):
    if request.fleet_secret != FLEET_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized hardware")

    existing_device = (db.query(Device)
                       .filter(Device.mac_address == request.mac_address)
                       .first())

    if existing_device:
        new_api_key = secrets.token_hex(32)
        existing_device.device_key = new_api_key
        db.commit()
        return {"device_key": new_api_key}

    new_api_key = secrets.token_hex(32)

    # Insert cleanly into the dedicated hardware table
    new_device = Device(
        mac_address=request.mac_address,
        device_key=new_api_key
        # owner_id is left empty automatically
    )

    db.add(new_device)
    db.commit()

    return {"device_key": new_api_key}


@router.post("/track")
async def receive_gps(payload: GPSPayload, db: Session = Depends(get_db), device: device_model.Device = Depends(get_current_device)):
    """ESP32 calls this continuously using X-Device-Key."""

    # 1. Create the database record
    new_gps_record = TrackingData(
        device_id=device.id,
        latitude=payload.latitude,
        longitude=payload.longitude,
        speed=payload.speed
    )

    db.add(new_gps_record)
    db.commit()

    # 2. Extract data into a plain Python dictionary for the WebSocket
    live_data = {
        "mac_address": device.mac_address,
        "lat": payload.latitude,
        "lng": payload.longitude,
        "speed": payload.speed
    }

    # 3. Broadcast the dictionary instead of the SQLAlchemy object
    await manager.broadcast_to_device(device.mac_address, live_data)

    return {
        "status": "success",
        "message": f"GPS data saved for device {device.mac_address}"
    }