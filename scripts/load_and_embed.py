from app.qdrant_client import init_collection, add_documents_to_qdrant
from app.data_utils import load_dataset, prepare_points
from app.config import DATASET_PATH

if __name__ == "__main__":
    """
    Tạo Vector Database
    """

    # Load dữ liệu từ file JSON
    dataset = load_dataset(DATASET_PATH)

    # Khởi tạo collection Qdrant (xóa nếu đã tồn tại)
    init_collection(collection_name="graph_rag", vector_size=1024)

    # Tạo vector + payload
    points = prepare_points(dataset)

    # Đẩy dữ liệu vào Qdrant
    add_documents_to_qdrant(points, collection_name="graph_rag")

    print("Hoàn thành embedding và nạp dữ liệu vào Qdrant.")
