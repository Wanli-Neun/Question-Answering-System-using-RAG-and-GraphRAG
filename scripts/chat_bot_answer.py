import sys
import os

from app.config import OPENROUTER_MODELS
from app.answer_pipeline import answer_question, answer_question_openrouter

"""
Giúp người dùng đặt câu hỏi pháp lý và nhận câu trả lời từ hai mô hình: RAG, GraphRAG
Chạy liên tục cho đến khi người dùng nhập 'exit' hoặc 'quit'
"""

if __name__ == "__main__":
    while True:
        question = input("\nNhập câu hỏi pháp lý (hoặc 'exit' để thoát):\n> ").strip()
        if question.lower() in ["exit", "quit"]:
            print("\nKết thúc.")
            break

        print("\nĐang tạo câu trả lời từ Gemini...")
        answers_gemini = answer_question(question)

        print("\nCâu trả lời từ Gemini:")
        print("\n\tRAG Answer:")
        print(answers_gemini["RAG Answer"])
        print("\n\tGraphRAG Answer:")
        print(answers_gemini["GraphRAG Answer"])

        # Lặp qua các mô hình OpenRouter
        for model_name in OPENROUTER_MODELS:
            print(f"\nĐang gọi mô hình OpenRouter: {model_name}")
            try:
                answers_or = answer_question_openrouter(question, model_name=model_name)
                
                print(f"\nCâu trả lời từ {model_name}:")
                print("\n\tRAG Answer:")
                print(answers_or["RAG Answer"])

                print("\n\tGraphRAG Answer:")
                print(answers_or["GraphRAG Answer"])
            except Exception as e:
                print(f"\nLỗi khi gọi model {model_name}: {str(e)}")

        
