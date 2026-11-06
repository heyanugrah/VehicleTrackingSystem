from pydantic import BaseModel

class GPSQueryRequest(BaseModel):
    device_id: int
    question: str