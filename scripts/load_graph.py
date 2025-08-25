from app.graph_builder import load_data_to_neo4j
from app.config import DATASET_PATH

if __name__ == "__main__":
    """
    Tạo Graph Database
    """
    load_data_to_neo4j(DATASET_PATH)
