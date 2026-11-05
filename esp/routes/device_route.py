import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from esp.models import device_model
from esp.schemas.schema import ProvisionRequest, GPSPayload
from esp.services.device_auth import get_current_device
from esp.models.device_model import TrackingData, Device
from security.routes.security_route import require_user
from security.models import security_model
from ui.services.websocket_service import manager
from datetime import datetime, date, time

# This is the master password flashed to all your ESP32s
FLEET_SECRET = "esp_secret-123"
router = APIRouter(prefix="/device", tags=["Hardware Devices"])


@router.post("/provision")
def provision_device(request: ProvisionRequest, db: Session = Depends(get_db)):
    # 1. Hardware authentication (The ESP32 proves it belongs to your system)
    if request.fleet_secret != FLEET_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized hardware")

    existing_device = (db.query(Device)
                       .filter(Device.mac_address == request.mac_address)
                       .first())

    if existing_device:
        # If it's already in the database, just regenerate the key
        # (It keeps its existing owner_id if a user has already claimed it)
        new_api_key = secrets.token_hex(32)
        existing_device.device_key = new_api_key
        db.commit()
        return {"device_key": new_api_key}

    # 2. First-time registration (No owner yet)
    new_api_key = secrets.token_hex(32)

    new_device = Device(
        mac_address=request.mac_address,
        device_key=new_api_key,
        owner_id=None # Left empty until a user claims it via your web interface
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

    # 2. Extract data using exact keys the frontend expects
    live_data = {
        "mac_address": device.mac_address,
        "latitude": payload.latitude,   # Fixed key
        "longitude": payload.longitude, # Fixed key
        "speed": payload.speed
    }

    # 3. Broadcast to the Vue.js dashboard
    await manager.broadcast_to_device(device.mac_address, live_data)

    return {
        "status": "success",
        "message": f"GPS data saved for device {device.mac_address}"
    }

@router.post("/claim")
def claim_device(request: device_model.ClaimRequest,db: Session = Depends(get_db),current_user: security_model.DBUser = Depends(require_user)):

    # Find the device that the ESP32 just created in the DB
    device = db.query(Device).filter(Device.mac_address == request.mac_address).first()
    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found on network. Turn on the device first."
        )

    if device.owner_id == current_user.id:
        return {"message": "You already own this device"}

    if device.owner_id is not None:
        raise HTTPException(
            status_code=409,
            detail="Device is already claimed by another user."
        )

    # Link the device to the logged-in user
    device.owner_id = current_user.id
    db.commit()

    return {"message": "Device successfully claimed", "mac_address": device.mac_address}


@router.get("/user-devices")
def devices_all(
        db: Session = Depends(get_db),
        current_user: security_model.DBUser = Depends(require_user)
):
    devices = db.query(Device).filter(Device.owner_id == current_user.id).all()

    if not devices:
        raise HTTPException(
            status_code=404,
            detail="No devices found for this account."
        )

    # Return the actual data instead of {}
    return devices


@router.get("/history/{mac_address}/today")
async def get_today_history(mac_address: str, db: Session = Depends(get_db)):
    """Fetches all GPS coordinates for a specific device for the current day."""

    # 1. Verify the device exists
    device = db.query(device_model.Device).filter(device_model.Device.mac_address == mac_address).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    # 2. Calculate the start of today (midnight)
    today_start = datetime.combine(date.today(), time.min)

    # 3. Query the database for today's records
    # Note: Replace `.timestamp` with your actual column name (e.g., .created_at) if it differs
    history_records = db.query(TrackingData).filter(
        TrackingData.device_id == device.id,
        TrackingData.timestamp >= today_start
    ).order_by(TrackingData.timestamp.asc()).all()

    # 4. Format and return the list of coordinates
    return [
        {
            "latitude": record.latitude,
            "longitude": record.longitude,
            "speed": record.speed,
            "timestamp": record.timestamp
        }
        for record in history_records
    ]