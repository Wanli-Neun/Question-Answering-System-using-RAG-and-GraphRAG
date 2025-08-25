import torch
from bert_score import score as bert_score
from sentence_transformers import SentenceTransformer, util
from app.config import EMBEDDING_MODEL, GOOGLE_API_KEY
import google.generativeai as genai

# Cấu hình Gemini
genai.configure(api_key=GOOGLE_API_KEY)
genai_model = genai.GenerativeModel("models/gemini-1.5-flash-latest")

# Load model 1 lần
sbert_model = SentenceTransformer("VoVanPhuc/sup-SimCSE-VietNamese-phobert-base")
phobert_model = EMBEDDING_MODEL 

def gemini_evaluate_answer(question: str, gold: str, answer: str) -> str:
    """
    Dùng Gemini đánh giá câu trả lời bằng tiếng Việt
    """
    prompt = f"""
    Bạn là chuyên gia pháp lý. Hãy đánh giá mức độ đúng đắn, đầy đủ và liên quan của câu trả lời so với câu hỏi và câu trả lời chuẩn.

    Câu hỏi: {question}

    Câu trả lời chuẩn: {gold}

    Câu trả lời cần đánh giá: {answer}

    Trả lời bằng tiếng Việt. Chấm điểm từ 1 đến 10 trên thang điểm 10, và giải thích ngắn gọn vì sao.
    """
    try:
        response = genai_model.generate_content(prompt)
        return response.text.strip() if response.text else "Không có phản hồi từ Gemini."
    except Exception as e:
        return f"Lỗi gọi Gemini: {str(e)}"

def evaluate_answer(question: str, gold: str, answer: str) -> dict:
    """
    Đánh giá câu trả lời sử dụng 3 phương pháp:
    - BERTScore
    - SBERT Cosine Similarity
    - Gemini Evaluation
    """
    results = {}

    # BERTScore
    P, R, F1 = bert_score([answer], [gold], lang="vi", model_type="bert-base-multilingual-cased")
    results["BERTScore"] = {
        "Precision": round(P[0].item(), 4),
        "Recall": round(R[0].item(), 4),
        "F1": round(F1[0].item(), 4),
    }

    # SBERT Cosine Similarity
    emb_gold = sbert_model.encode(gold, convert_to_tensor=True)
    emb_answer = sbert_model.encode(answer, convert_to_tensor=True)
    cosine_sim = util.pytorch_cos_sim(emb_gold, emb_answer).item()
    results["SBERT_Cosine"] = round(cosine_sim, 4)

    # Gemini Evaluation
    # results["Gemini_Eval"] = gemini_evaluate_answer(question, gold, answer)

    return results
