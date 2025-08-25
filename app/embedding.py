from transformers import AutoTokenizer, AutoModel
from app.id_utils import parse_law_id
import torch

# Tải tokenizer và model PhoBERT-large
tokenizer = AutoTokenizer.from_pretrained("vinai/phobert-large")
model = AutoModel.from_pretrained("vinai/phobert-large")

model.eval()
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

def embed_text(text: str) -> list:
    """
    Mã hóa một đoạn văn bản đầu vào thành vector embedding
    """
    inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=512)
    inputs = {k: v.to(device) for k, v in inputs.items()}
    with torch.no_grad():
        outputs = model(**inputs)
    last_hidden_state = outputs.last_hidden_state
    embeddings = last_hidden_state.mean(dim=1).squeeze()
    return embeddings.cpu().tolist()

def embed_corpus_entry(entry: dict) -> list:
    """
    Tạo vector embedding cho một mục trong dữ liệu luật

    Ghép nối các trường 'topic' và 'summary' từ entry để tạo văn bản đầu vào
    Nếu có trường 'entities', sẽ được đưa thêm vào cuối văn bản để cung cấp ngữ cảnh bổ sung
    Sau đó mã hóa thành vector bằng PhoBERT
    """
    topic = entry.get("topic", "").strip()
    summary = entry.get("summary", "").strip()
    entities = entry.get("entities", [])

    # Kết hợp topic và summary
    combined_text = f"{topic}. {summary}" if topic else summary

    # Thêm entities vào cuối văn bản
    if entities:
        combined_text += f" Entities: {', '.join(entities)}"

    return embed_text(combined_text)
