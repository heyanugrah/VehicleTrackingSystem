import chromadb

from chromadb.utils.embedding_functions import (
    SentenceTransformerEmbeddingFunction
)

client = chromadb.PersistentClient(
    path="./gps_vector_db"
)

embedding_function = SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

collection = client.get_or_create_collection(
    name="gps_tracking",
    embedding_function=embedding_function
)


def store_gps_stream(gps_stream, device_id):

    documents = []

    for point in gps_stream:

        document = (
            f"Device {device_id} recorded a GPS location "
            f"at {point['time']}. "
            f"Latitude: {point['lat']}. "
            f"Longitude: {point['lon']}. "
            f"Movement status: {point['status']}. "
            f"Distance from previous point: "
            f"{point['distance_from_previous_m']} metres."
        )

        documents.append(document)

    if not documents:
        return 0

    collection.upsert(
        ids=[
            f"{device_id}_{i}_{point['time']}"
            for i, point in enumerate(gps_stream)
        ],
        documents=documents,
        metadatas=[
            {
                "device_id": device_id,
                "date": point["time"][:10],
                "status": point["status"]
            }
            for point in gps_stream
        ]
    )

    return len(documents)