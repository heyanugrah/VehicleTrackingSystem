from sqlalchemy import text
from database import engine
from sqlalchemy import text
from database import engine


# --------------------------------------------------
# 1. Fetch new GPS records
# --------------------------------------------------
def fetch_new_gps_records(device_id: int, last_record_id: int, user_id: int):
    query = text("""
        SELECT
            v.id,
            v.device_id,
            v.latitude,
            v.longitude,
            v.speed,
            v.timestamp
        FROM vehicle_tracking_data v
        JOIN devices d ON v.device_id = d.id
        WHERE v.device_id = :device_id
          AND d.owner_id = :user_id
          AND v.id > :last_record_id
        ORDER BY v.id ASC
        LIMIT 100
    """)

    with engine.connect() as connection:
        records = connection.execute(
            query,
            {
                "device_id": device_id,
                "last_record_id": last_record_id,
                "user_id": user_id
            }
        ).mappings().all()

    return [dict(record) for record in records]


# --------------------------------------------------
# 2. Convert database records into GPS stream
# --------------------------------------------------
def create_gps_stream(records):
    gps_stream = []

    for record in records:
        gps_stream.append({
            "id": record["id"],
            "device_id": record["device_id"],
            "time": record["timestamp"].isoformat() if record["timestamp"] else None,
            "lat": float(record["latitude"]),
            "lon": float(record["longitude"]),
            "speed": float(record["speed"]) if record["speed"] is not None else None
        })

    return gps_stream


# --------------------------------------------------
# 3. Fetch active devices
# --------------------------------------------------
def fetch_active_devices():
    query = """
        SELECT
            id AS device_id,
            owner_id AS user_id
        FROM devices
        WHERE is_active = 1
          AND owner_id IS NOT NULL
    """

    params = {}

    with engine.connect() as connection:
        records = connection.execute(
            text(query),
            params
        ).mappings().all()

    return [dict(record) for record in records]



def device_belongs_to_user(device_id: int, user_id: int) -> bool:
    """
    Check whether a device belongs to the specified user.

    Returns:
        bool: True if the device belongs to the user, otherwise False.
    """

    query = text("""
        SELECT EXISTS (
            SELECT 1
            FROM devices
            WHERE id = :device_id
              AND owner_id = :user_id
        )
    """)

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {
                "device_id": device_id,
                "user_id": user_id
            }
        ).scalar()

    return bool(result)