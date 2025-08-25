from app.context_builder import build_enriched_context, build_rag_context
import google.generativeai as genai
from app.config import GOOGLE_API_KEY, OPENROUTER_API_KEY
from openai import OpenAI


# Cấu hình Gemini với API key
genai.configure(api_key=GOOGLE_API_KEY)

# Khởi tạo client OpenAI cho OpenRouter
client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1"
)

def answer_question(question: str, model_name="models/gemini-1.5-flash-latest", max_tokens=512) -> dict:
    """
    Trả về cả 2 câu trả lời:
    - RAG Answer: dựa vào vector search trong Qdrant.
    - GraphRAG Answer: kết hợp vector + dữ kiện semantic từ Neo4j.
    """    

    context_rag = build_rag_context(question)
    context_graphrag = build_enriched_context(question)

    if not context_graphrag.strip() and not context_rag.strip():
        return "Không tìm thấy thông tin pháp lý phù hợp để trả lời câu hỏi. Vui lòng kiểm tra lại nội dung câu hỏi."

    prompt_rag = f"""
    Bạn là trợ lý pháp lý. Hãy sử dụng đúng ngữ cảnh pháp lý dưới đây để trả lời câu hỏi bằng tiếng Việt.

    Câu hỏi: {question}

    Ngữ cảnh pháp lý trích xuất:
    {context_rag}

    Dựa trên ngữ cảnh trên, hãy trả lời ngắn gọn, chính xác, có thể dẫn điều luật (nếu cần). Không phán đoán thêm nếu ngữ cảnh không đủ thông tin.
    """

    prompt_graphrag = f"""
    Bạn là trợ lý pháp lý. Hãy sử dụng đúng ngữ cảnh pháp lý dưới đây để trả lời câu hỏi bằng tiếng Việt.

    Câu hỏi: {question}

    Ngữ cảnh pháp lý trích xuất:
    {context_graphrag}

    Dựa trên ngữ cảnh trên, hãy trả lời ngắn gọn, chính xác, có thể dẫn điều luật (nếu cần). Không phán đoán thêm nếu ngữ cảnh không đủ thông tin.
    """

    try:
        genai_model = genai.GenerativeModel(model_name)
        response_rag = genai_model.generate_content(prompt_rag)
        answer_rag = response_rag.text.strip() if response_rag.text else "Không có phản hồi từ mô hình."
    except Exception as e:
        answer_rag = f"Đã xảy ra lỗi khi tạo câu trả lời từ RAG: {str(e)}"


    try:
        genai_model = genai.GenerativeModel(model_name)
        response_graphrag = genai_model.generate_content(prompt_graphrag)
        answer_graphrag = response_graphrag.text.strip() if response_graphrag.text else "Không có phản hồi từ mô hình."
    except Exception as e:
        answer_graphrag = f"Đã xảy ra lỗi khi tạo câu trả lời từ GraphRAG: {str(e)}"

    return {
        "RAG Answer": answer_rag,
        "GraphRAG Answer": answer_graphrag
    }

def answer_question_openrouter(question: str, model_name: str = "mistralai/mistral-7b-instruct") -> dict:
    """
    Sinh câu trả lời bằng OpenRouter LLM API (Claude, Mistral, LLaMA, ...).
    Trả về kết quả cho cả RAG và GraphRAG.
    """
    context_rag = build_rag_context(question)
    context_graphrag = build_enriched_context(question)

    if not context_graphrag.strip() and not context_rag.strip():
        return {
            "RAG Answer": "Không tìm thấy thông tin pháp lý phù hợp để trả lời câu hỏi.",
            "GraphRAG Answer": "Không tìm thấy thông tin pháp lý phù hợp để trả lời câu hỏi."
        }

    prompt_rag = f"""
    Bạn là trợ lý pháp lý. Hãy sử dụng đúng ngữ cảnh pháp lý dưới đây để trả lời câu hỏi bằng tiếng Việt.

    Câu hỏi: {question}

    Ngữ cảnh pháp lý trích xuất:
    {context_rag}

    Dựa trên ngữ cảnh trên, hãy trả lời ngắn gọn, chính xác, có thể dẫn điều luật (nếu cần). Không phán đoán thêm nếu ngữ cảnh không đủ thông tin.
    """

    prompt_graphrag = f"""
    Bạn là trợ lý pháp lý. Hãy sử dụng đúng ngữ cảnh pháp lý dưới đây để trả lời câu hỏi bằng tiếng Việt.

    Câu hỏi: {question}

    Ngữ cảnh pháp lý trích xuất:
    {context_graphrag}

    Dựa trên ngữ cảnh trên, hãy trả lời ngắn gọn, chính xác, có thể dẫn điều luật (nếu cần). Không phán đoán thêm nếu ngữ cảnh không đủ thông tin.
    """

    try:
        response_rag = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "Bạn là trợ lý pháp lý thông minh và chính xác."},
                {"role": "user", "content": prompt_rag}
            ],
            temperature=0.2
        )
        answer_rag = response_rag.choices[0].message.content.strip()
    except Exception as e:
        answer_rag = f"Lỗi OpenRouter RAG: {str(e)}"

    try:
        response_graphrag = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "Bạn là trợ lý pháp lý thông minh và chính xác."},
                {"role": "user", "content": prompt_graphrag}
            ],
            temperature=0.2
        )
        answer_graphrag = response_graphrag.choices[0].message.content.strip()
    except Exception as e:
        answer_graphrag = f"Lỗi OpenRouter GraphRAG: {str(e)}"

    return {
        "RAG Answer": answer_rag,
        "GraphRAG Answer": answer_graphrag
    }