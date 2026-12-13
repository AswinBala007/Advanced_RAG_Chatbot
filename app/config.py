import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    # --- GEMINI EMBEDDINGS ---
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    # --- VECTOR DB (QDRANT) ---
    QDRANT_URL = os.getenv("QDRANT_CLUSTER_ENDPOINT")
    QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
    QDRANT_COLLECTION = "enterprise_rag_collection"

    # --- REASONING ENGINE (GROQ) ---
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = "qwen/qwen3.8-27b"
    GROQ_FALLBACK_API_KEY = os.getenv("GROQ_FALLBACK_API_KEY")
    HF_TOKEN = os.getenv("HF_TOKEN")

    # --- LLM GATEWAY (PORTKEY) ---
    # PORTKEY_API_KEY = os.getenv("PORTKEY_API_KEY")
    PORTKEY_CONFIG_ID = (os.getenv("PORTKEY_CONFIG_ID") or "").strip()
    PORTKEY_LOCAL_BASE_URL = os.getenv("PORTKEY_LOCAL_BASE_URL", "http://localhost:8787/v1")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    USE_LOCAL_OLLAMA = os.getenv("USE_LOCAL_OLLAMA", "true").strip().lower() in {"1", "true", "yes", "on"}
    USE_PORTKEY_LOCAL = os.getenv("USE_PORTKEY_LOCAL", "false").strip().lower() in {"1", "true", "yes", "on"}
    GROQ_SLUG = "rag"
    GROQ_SLUG_2 = "brag"

    OLLAMA_MODEL_NAME = os.getenv("OLLAMA_MODEL_NAME", "mistral:7b")

    
    # # --- OBSERVABILITY ---
    # LANGSMITH_TRACING = os.getenv("LANGSMITH_TRACING", "true")
    # LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
    # LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT", "rag_scale_test")
    # LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")

# Apply LangChain environment variables for automatic tracing
# os.environ["LANGCHAIN_TRACING_V2"] = os.getenv("LANGSMITH_TRACING", "true")
# os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGSMITH_API_KEY", "")
# os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGSMITH_PROJECT", "rag_scale_test")
# os.environ["LANGCHAIN_ENDPOINT"] = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")

settings = Settings()