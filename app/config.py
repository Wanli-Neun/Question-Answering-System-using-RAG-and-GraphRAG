# Qdrant and Neo4j configs
QDRANT_HOST = "http://localhost:6333"

NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "admin123"

# Embedding model
EMBEDDING_MODEL = "vinai/phobert-large"

# API Keys (khai báo trực tiếp)

# GOOGLE_API_KEY = "AIzaSyATgS-hjoxTGPGWt0DU8DA6Qefsd_uaopE"
# OPENROUTER_API_KEY = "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"

# GOOGLE_API_KEY = "AIzaSyBRAZzh1UtlCItH3TPZWjw7Z3jVmXy2g-E"
# OPENROUTER_API_KEY = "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"

# GOOGLE_API_KEY = "AIzaSyDPHZxHv-InsyvWJwTAz07a_6Ml8myvQsI"
# OPENROUTER_API_KEY = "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"

GOOGLE_API_KEY = "AIzaSyBIZ3XMr-GplCe2lWywiM53JAzI9OZ9XkE"
OPENROUTER_API_KEY = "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"
#Dataset Path
DATASET_PATH = "data/dataset_v2.json"

#Danh sách các model lấy từ OpenRouter
OPENROUTER_MODELS = [
    "meta-llama/llama-3-8b-instruct",
    "mistralai/mixtral-8x7b-instruct",
    "anthropic/claude-3-haiku"
]

