import asyncio
from functools import lru_cache

from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter


geolocator = Nominatim(
    user_agent="vehicle_tracking_application",
    timeout=10
)

reverse = RateLimiter(
    geolocator.reverse,
    min_delay_seconds=1,
    max_retries=1,
    error_wait_seconds=2,
    swallow_exceptions=True,
    return_value_on_exception=None
)


@lru_cache(maxsize=1000)
def get_location_name(latitude: float, longitude: float):

    try:
        location = reverse(
            (latitude, longitude),
            exactly_one=True,
            language="en"
        )

        if location:
            return location.address

        return "Location unavailable"

    except Exception as e:
        print(f"Geocoding error: {e}")
        return "Unable to identify location"


async def reverse_geocode(latitude: float, longitude: float):

    return await asyncio.to_thread(
        get_location_name,
        round(latitude, 5),
        round(longitude, 5)
    )