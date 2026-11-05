import logging
from apscheduler.schedulers.background import BackgroundScheduler

from gps.service.gps_data_service import (
    fetch_new_gps_records,
    fetch_active_devices,
    create_gps_stream
)
from gps.service.gps_vector_service import (
    store_gps_chunks,
    get_last_indexed_record_id,
    CHUNK_SIZE
)

logger = logging.getLogger(__name__)


def process_all_devices():
    logger.info("schedular started")

    try:
        # Fetch all active users and their devices
        devices = fetch_active_devices()
        logger.info("Found %s active devices", len(devices))

        for device in devices:
            user_id = device["user_id"]
            device_id = device["device_id"]

            try:
                # 1. Get last indexed record ID
                # Separate checkpoint for each user and device
                last_record_id = get_last_indexed_record_id(user_id, device_id)

                # 2. Fetch new GPS records
                # Validate device ownership
                records = fetch_new_gps_records(device_id, last_record_id, user_id)

                # 3. Check complete chunk availability
                if len(records) < CHUNK_SIZE:
                    logger.info(
                        "User %s Device %s: Waiting for records. Found %s",
                        user_id, device_id, len(records)
                    )
                    continue

                # 4. Convert database records into GPS stream
                gps_stream = create_gps_stream(records)

                # 5. Store GPS chunks in ChromaDB
                stored = store_gps_chunks(gps_stream, user_id, device_id)

                logger.info(
                    "User %s Device %s: Successfully stored %s chunks",
                    user_id, device_id, stored
                )

            except Exception:
                logger.exception(
                    "Failed to process User %s Device %s",
                    user_id, device_id
                )

    except Exception:
        logger.exception("GPS scheduler failed")


scheduler = BackgroundScheduler(timezone="Asia/Kolkata")


def start_scheduler():
    if scheduler.running:
        logger.info("Scheduler is already running")
        return

    scheduler.add_job(
        process_all_devices,
        trigger="interval",
        seconds=10,
        id="gps_processing_job",
        replace_existing=True,
        max_instances=1,
        coalesce=True
    )

    scheduler.start()
    logger.info("GPS scheduler started")


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("GPS scheduler stopped")