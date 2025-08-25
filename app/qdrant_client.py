from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance
from app.config import QDRANT_HOST

client = QdrantClient(url=QDRANT_HOST)

def init_collection(collection_name="graph_rag", vector_size=1024, distance=Distance.COSINE):
    """
    Tạo collection
    """
    try:
        collections = client.get_collections()
        existing = any(c.name == collection_name for c in collections.collections)
        if existing:
            client.delete_collection(collection_name=collection_name)
        client.recreate_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=distance)
        )
        print(f"Collection '{collection_name}' created with vector size {vector_size}.")
    except Exception as e:
        print(f"Error initializing collection: {e}")

def add_documents_to_qdrant(dataset: list, collection_name="graph_rag"):
    """
    Nạp danh sách các vector embedding + payload vào collection Qdrant
    """
    points = []
    for item in dataset:
        point = PointStruct(
            id=item["id"],
            vector=item["vector"],
            payload=item.get("payload", {})
        )
        points.append(point)

    try:
        client.upsert(collection_name=collection_name, points=points)
        print(f"Upserted {len(points)} points into collection '{collection_name}'.")
    except Exception as e:
        print(f"Error upserting points: {e}")

def search_vectors(query_vector: list, collection_name="graph_rag", top_k=50):
    """
    Truy vấn tìm top_k vector gần nhất theo cosine similarity
    """
    try:
        results = client.search(collection_name=collection_name, query_vector=query_vector, limit=top_k)
        return results
    except Exception as e:
        print(f"Error searching vectors: {e}")
        return []
