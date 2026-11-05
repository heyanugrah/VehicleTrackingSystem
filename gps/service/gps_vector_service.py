import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

# Initialize ChromaDB
chroma_client = chromadb.PersistentClient(path="./gps_vector_db")

embedding_function = SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

collection = chroma_client.get_or_create_collection(
    name="vehicle_tracking_history",
    embedding_function=embedding_function
)

CHUNK_SIZE = 20


# Get last indexed record ID for a particular user and device
def get_last_indexed_record_id(user_id: int, device_id: int):
    """
        Fetch new GPS records for a specific user's active device.

        Only records with an ID greater than last_record_id are fetched.
        Records are returned in ascending ID order, with a maximum of 100 records.

        Args:
            device_id (int): Device ID.
            last_record_id (int): Last successfully indexed GPS record ID.
            user_id (int): Owner's user ID.

        Returns:
            list[dict]: List of new GPS records. Example:
            [
                {
                    "id": 101,
                    "device_id": 5,
                    "latitude": 12.2958,
                    "longitude": 76.6394,
                    "speed": 45.5,
                    "timestamp": datetime.datetime(2026, 11, 4, 10, 30, 0)
                },
                ...
            ]
        """
    result = collection.get(
        where={
            "$and": [
                {"user_id": int(user_id)},
                {"device_id": int(device_id)}
            ]
        },
        include=["metadatas"]
    )

    if not result["metadatas"]:
        return 0

    return max(metadata["last_record_id"] for metadata in result["metadatas"])


# Create GPS documents
def create_gps_documents(records: list, user_id: int, device_id: int):
    documents = []
    metadatas = []
    ids = []

    # Process complete batches of 20
    for start in range(0, len(records) - CHUNK_SIZE + 1, CHUNK_SIZE):
        batch = records[start:start + CHUNK_SIZE]

        lines = [
            "Vehicle GPS tracking history.",
            f"User ID: {user_id}",
            f"Device ID: {device_id}",
            f"Number of GPS records: {len(batch)}"
        ]

        for point in batch:
            speed = point["speed"] if point["speed"] is not None else "unknown"
            lines.append(
                f"At {point['time']}, vehicle location was "
                f"latitude {point['lat']} and longitude {point['lon']}. "
                f"Speed: {speed}."
            )

        documents.append("\n".join(lines))

        first_id = int(batch[0]["id"])
        last_id = int(batch[-1]["id"])

        # Include user ID in document ID
        ids.append(f"gps_user_{user_id}_device_{device_id}_{first_id}_{last_id}")

        metadatas.append({
            "user_id": int(user_id),
            "device_id": int(device_id),
            "first_record_id": first_id,
            "last_record_id": last_id,
            "report_date": str(batch[0]["time"])[:10],
            "document_type": "gps_tracking_chunk"
        })

    return ids, documents, metadatas


# Store GPS chunks in ChromaDB
def store_gps_chunks(records: list, user_id: int, device_id: int):
    ids, documents, metadata = create_gps_documents(records, user_id, device_id)

    if not documents:
        return 0

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadata
    )

    return len(documents)