import gradio as gr
from app.answer_pipeline import answer_question, answer_question_openrouter
from app.config import OPENROUTER_MODELS

def chatbot_interface(question):
    if not question.strip():
        return "Vui lòng nhập câu hỏi."

    output = ""

    try:
        output += "\t**Model: Gemini**\n"
        answers = answer_question(question)
        output += f"\n**RAG Answer:**\n{answers['RAG Answer']}"
        output += f"\n\n**GraphRAG Answer:**\n{answers['GraphRAG Answer']}"

        for model in OPENROUTER_MODELS:
            output += f"\n\n\t**Model: {model}**\n"
            try:
                answers_or = answer_question_openrouter(question, model_name=model)
                output += f"\n**RAG Answer:**\n{answers_or['RAG Answer']}"
                output += f"\n\n**GraphRAG Answer:**\n{answers_or['GraphRAG Answer']}"
            except Exception as e:
                output += f"\n❌ Lỗi với {model}: {str(e)}"

    except Exception as e:
        output = f"❌ Đã xảy ra lỗi: {str(e)}"

    return output

# Tạo Gradio UI
iface = gr.Interface(
    fn=chatbot_interface,
    inputs=gr.Textbox(label="Nhập câu hỏi pháp lý", placeholder="Ví dụ: Người lao động có quyền gì khi nghỉ việc?"),
    outputs=gr.Markdown(label="Câu trả lời từ các mô hình"),
    title="🔍 GraphRAG & RAG Chatbot",
    description="Đặt câu hỏi pháp lý và nhận câu trả lời từ các phương pháp RAG & GraphRAG",
    allow_flagging="never",
    theme="soft"
)

if __name__ == "__main__":
    iface.launch()
