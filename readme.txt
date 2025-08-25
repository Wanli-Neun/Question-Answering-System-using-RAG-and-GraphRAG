Cài đặt docker
	Chạy lệnh tạo container qdrant (docker run -d --name qdrant -p 6333:6333 -e QDRANT__SETTINGS__SERVICE__HOST="0.0.0.0" -e QDRANT__SETTINGS__SERVICE__PORT="6333" qdrant/qdrant:v1.0.0)
	Chạy lệnh tạo container neo4j (docker run -d --name neo4j -p 7687:7687 -p 7474:7474 -e NEO4J_AUTH="neo4j/admin123" neo4j:latest)
Cài đặt môi trường ảo (pip install virtualenv)
	Tạo môi trường ảo (python -m venv venv)
	Chạy môi trường ảo (.\venv\Scripts\activate)
	Thoát môi trường ảo (deactivate)
Cài đặt thư viện
	Cài các thư viện trong file requirementx.txt (pip install -r requirements.txt)
Load dữ liệu vào qdrant
	Chạy file load_and_embed dưới dạng module (python -m scripts.load_and_embed)
Load dữ liệu vào neo4j
	Chạy file load_graph dưới dạng module (python -m scripts.load_graph)
Chạy chatbot
	Chạy file chat_bot_answer dưới dạng module (python -m scripts.chat_bot_answer)
		+ Nhập câu hỏi để nhận câu trả lời
		+ Nhập exit để thoát
Đánh giá các model
	Chạy file run_evaluate.py dưới dạng module (python -m scripts.run_evaluate)
Vẽ biểu đồ biểu diễn các chỉ số
	Di chuyển file evaluation_results.csv vào thư mục data
	Vẽ biểu đồ
		Chạy file draw_graph dưới dạng module (python -m scripts.draw_graph)

** Luôn chạy môi trường ảo và 2 container tương ứng với qdrant và neo4j trong docker trước khi chạy bất kỳ file python nào
** Không đổi tên bất kỳ file nào
** Trong file config.py
	Chỉnh sửa GOOGLE_API_KEY (lấy key ở https://aistudio.google.com/app/apikey)
		Nhấn create API Key để tạo key
	Chỉnh sửa OPENROUTER_API_KEY (lấy key ở https://openrouter.ai/settings/keys)
		Nhấn create API Key để tạo key