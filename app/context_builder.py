import textwrap
from app.embedding import embed_text
from app.qdrant_client import search_vectors
from app.neo4j_query import get_semantic_info
from app.id_utils import denormalize_law_id_point, parse_law_id, normalize_law_ids


IMPORTANT_KEYWORDS = {
    "quyền": "rights",
    "nghĩa vụ": "obligations",
    "điều kiện": "conditions",
    "trừ": "exceptions",
    "chế tài": "sanctions",
    "xử phạt": "actions",
    "áp dụng": "target_groups"
}

def prioritize_fields(question: str):
    question = question.lower()
    priorities = set()
    for keyword, field in IMPORTANT_KEYWORDS.items():
        if keyword in question:
            priorities.add(field)
    return priorities

def build_enriched_context(question: str, top_k: int = 50, max_per_field: int = 3) -> str:
    """
    Tạo ngữ cảnh để sử dụng cho GraphRAG
    """
    query_vector = embed_text(question)
    results = search_vectors(query_vector, top_k=top_k)
    priorities = prioritize_fields(question)

    context_blocks = []
    for result in results:
        law_id = result.payload.get("original_id")
        if not law_id:
            continue

        semantic = get_semantic_info(law_id)
        if not semantic:
            continue

        # Bỏ qua nếu là node ảo
        if semantic['summary'] and semantic['summary'].startswith("[Tự tạo"):
            continue

        def format_field(name: str, values: list):
            if priorities and name not in priorities:
                return None  # bỏ qua nếu không nằm trong ưu tiên
            if not values:
                return f"{name.replace('_', ' ').title()}: Không có"
            selected = values[:max_per_field]
            return f"{name.replace('_', ' ').title()}:\n- " + "\n- ".join(selected)

        fields = [
            "rights", "obligations", "conditions", "exceptions",
            "sanctions", "actions", "target_groups", "references"
        ]

        block_lines = [
            f"{parse_law_id(denormalize_law_id_point(law_id))}",
            f"Nội dung: {semantic['text']}"
        ]

        if "obligations" in semantic:
            semantic["obligations"] = normalize_law_ids(semantic["obligations"])
        if "conditions" in semantic:
            semantic["conditions"] = normalize_law_ids(semantic["conditions"])
        if "exceptions" in semantic:
            semantic["exceptions"] = normalize_law_ids(semantic["exceptions"])
        if "references" in semantic:
            semantic["references"] = normalize_law_ids(semantic["references"])

        for field in fields:
            section = format_field(field, semantic.get(field, []))
            if section:
                block_lines.append(section)

        context_blocks.append("\n".join(block_lines))

    return "\n\n".join(context_blocks)

def build_rag_context(question: str, top_k: int = 20, max_per_field: int = 3) -> str:
    """
    Tạo ngữ cảnh để sử dụng cho RAG
    """
    # Tìm kiếm các vector liên quan từ Qdrant
    query_vector = embed_text(question)
    results = search_vectors(query_vector, top_k=top_k)
    
    context_blocks = []
    
    for result in results:
        payload = result.payload
        law_id = payload.get("original_id")
        if not law_id:
            continue
        
        # Trích xuất chỉ thông tin 'text' từ payload
        text = payload.get("text", "").strip()
        
        if not text:
            continue

        # Thêm thông tin 'text' vào ngữ cảnh
        context_blocks.append(f"{parse_law_id(denormalize_law_id_point(law_id))} : {text}")
    
    # Trả về ngữ cảnh được tổng hợp từ các kết quả tìm kiếm, chỉ bao gồm 'text'
    return "\n\n".join(context_blocks)
