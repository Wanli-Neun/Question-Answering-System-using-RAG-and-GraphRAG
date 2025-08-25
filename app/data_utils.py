import json
import uuid
from app.embedding import embed_corpus_entry

def load_dataset(file_path: str) -> list:
    """
    Đọc dữ liệu JSON từ file
    """
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data

def create_payload(entry: dict) -> dict:
    """
    Tạo payload tối ưu để lưu trong Qdrant
    """
    return {
        "original_id": entry.get("id"),
        "topic": entry.get("topic", "").strip(),
        "text": entry.get("text", "").strip(),
        "summary": entry.get("summary", "").strip(),
        "legal_type": entry.get("legal_type", "").strip(),
        "tags": entry.get("tags", [])[:5],
        "entities": entry.get("entities", [])[:10],

        # Thêm các trường để hỗ trợ filter
        "chapter": entry.get("chapter", 0),
        "article": entry.get("article", 0),
        "clause": entry.get("clause", 0),
        "point": entry.get("point", "").strip(),  # Giữ nguyên chữ cái nếu có

        # Các trường mở rộng cho semantic
        "rights": entry.get("rights", [])[:10],
        "obligations": entry.get("obligations", [])[:10],
        "actions": entry.get("actions", [])[:10],
        "conditions": entry.get("conditions", [])[:10],
        "exceptions": entry.get("exceptions", [])[:10],
        "sanctions": entry.get("sanctions", [])[:10],
        "target_group": entry.get("target_group", [])[:10],
        "duration": entry.get("duration", ""),
        "law_reference": entry.get("law_reference", [])[:10],
    }

def prepare_points(dataset: list) -> list:
    """
    Tạo danh sách điểm gồm: UUID, vector embedding và payload
    """
    points = []
    for entry in dataset:
        vector = embed_corpus_entry(entry)
        payload = create_payload(entry)
        point = {
            "id": str(uuid.uuid4()),
            "vector": vector,
            "payload": payload
        }
        points.append(point)
    return points

