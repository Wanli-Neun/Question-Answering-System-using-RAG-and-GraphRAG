import json
import random
import time
import pandas as pd
import os
from app.answer_pipeline import answer_question, answer_question_openrouter
from app.evaluate import evaluate_answer
from app.config import OPENROUTER_MODELS

OUTPUT_FILE = "evaluation_results.csv"

def write_result_to_csv(result: dict, header_written: bool):
    """
    Ghi kết quả vào file CSV, bao gồm Precision, Recall, F1, SBERT Cosine, câu trả lời gốc và câu trả lời mô hình.
    """
    df = pd.DataFrame([result])
    df.to_csv(OUTPUT_FILE, mode='a', header=not header_written, index=False)

def run_evaluation(num_questions: int = 10):
    """
    Đánh giá câu trả lời được áp dụng RAG và GraphRAG và ghi kết quả ngay vào CSV
    """

    # Load dữ liệu ground truth
    with open("data/ground_truth_question.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    if num_questions > len(data):
        print(f"Số lượng câu hỏi yêu cầu ({num_questions}) vượt quá tổng số câu hỏi ({len(data)}). Sẽ sử dụng toàn bộ.")
        num_questions = len(data)

    selected = random.sample(data, num_questions)

    header_written = os.path.exists(OUTPUT_FILE)

    for i, item in enumerate(selected, start=1):
        question = item["question"]
        gold = item["reference_answer"]

        print(f"\n\tCÂU HỎI [{i}/{num_questions}]: {question}")
        print(f"Đáp án chuẩn: {gold}")

        # Gemini
        print(f"\n----- Đang gọi mô hình: Gemini -----")
        answers = answer_question(question)

        for model_type in ["RAG Answer", "GraphRAG Answer"]:
            model_name = f"Gemini - {model_type}"
            output = answers.get(model_type, "")
            score = evaluate_answer(question, gold, output)

            print(f"\n{model_type}:\n{output}")
            print(f"\nĐánh giá:")
            print(f"  • BERTScore: P={score['BERTScore']['Precision']}, R={score['BERTScore']['Recall']}, F1={score['BERTScore']['F1']}")
            print(f"  • SBERT Cosine: {score['SBERT_Cosine']}")

            result = {
                "Model": model_name,
                "Precision": score["BERTScore"]["Precision"],
                "Recall": score["BERTScore"]["Recall"],
                "F1": score["BERTScore"]["F1"],
                "SBERT_Cosine": score["SBERT_Cosine"],
                "Referencce_Answer": gold,
                "Model_Answer": output
            }

            write_result_to_csv(result, header_written)
            header_written = True

        # OpenRouter Models
        for model in OPENROUTER_MODELS:
            print(f"\n----- Đang gọi mô hình: {model} -----")
            answers = answer_question_openrouter(question, model_name=model)

            for model_type in ["RAG Answer", "GraphRAG Answer"]:
                model_name_full = f"{model} - {model_type}"
                output = answers.get(model_type, "")
                score = evaluate_answer(question, gold, output)

                print(f"\n{model_type}:\n{output}")
                print(f"\nĐánh giá:")
                print(f"  • BERTScore: P={score['BERTScore']['Precision']}, R={score['BERTScore']['Recall']}, F1={score['BERTScore']['F1']}")
                print(f"  • SBERT Cosine: {score['SBERT_Cosine']}")

                result = {
                    "Model": model_name_full,
                    "Precision": score["BERTScore"]["Precision"],
                    "Recall": score["BERTScore"]["Recall"],
                    "F1": score["BERTScore"]["F1"],
                    "SBERT_Cosine": score["SBERT_Cosine"],
                    "Reference_Answer": gold,
                    "Model_Answer": output
                }

                write_result_to_csv(result, header_written)
                header_written = True

        time.sleep(120)

    print(f"\n\tĐã ghi kết quả vào {OUTPUT_FILE} sau mỗi lần đánh giá.")

if __name__ == "__main__":
    run_evaluation(num_questions=20)
