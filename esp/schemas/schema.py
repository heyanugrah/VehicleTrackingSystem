from pydantic import BaseModel

class ProvisionRequest(BaseModel):
    mac_address: str
    fleet_secret: str

class GPSPayload(BaseModel):
    latitude: float
    longitude: float
    speed: float = 0.0