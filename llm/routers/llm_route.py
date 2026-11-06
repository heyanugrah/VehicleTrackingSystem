from fastapi import APIRouter, Depends, HTTPException

from gps.service.gps_data_service import device_belongs_to_user
from llm.models.query_model import GPSQueryRequest
from llm.services.gps_rag_service import ask_vehicle_question, extract_coordinates
from models import security_model
from routes.security_route import require_user
from llm.services.geocoding_service import reverse_geocode

router = APIRouter(
    prefix="/gps",
    tags=["GPS Query"]
)


@router.post("/ask")
async def ask_gps_question(
    request: GPSQueryRequest,
    current_user: security_model.DBUser = Depends(require_user)
):

    user_id = current_user.id
    device_id = request.device_id

    if not device_belongs_to_user(device_id, user_id):
        raise HTTPException(
            status_code=403,
            detail="You do not have access to this device"
        )

    # Generate answer using RAG and Ollama
    result = await ask_vehicle_question(
        user_id=user_id,
        device_id=device_id,
        question=request.question
    )

    # Extract answer string from dictionary
    answer = result["answer"]

    # Extract GPS coordinates
    coordinates = extract_coordinates(answer)

    # Convert coordinates into actual locations
    locations = []

    for point in coordinates:
        location_name = await reverse_geocode(
            point["latitude"],
            point["longitude"]
        )

        locations.append({
            **point,
            "location": location_name
        })

    return {
        "device_id": device_id,
        "question": request.question,
        "answer": answer,
        "records_found": result["records_found"],
        "sources": result["sources"],
        "locations": locations
    }