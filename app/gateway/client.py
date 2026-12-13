import logfire
from portkey_ai import Portkey, createHeaders, PORTKEY_GATEWAY_URL
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq
from app.config import settings


PORTKEY_CONFIG_ID = (settings.PORTKEY_CONFIG_ID or "").strip()
PORTKEY_LOCAL_BASE_URL = settings.PORTKEY_LOCAL_BASE_URL
OLLAMA_BASE_URL = settings.OLLAMA_BASE_URL
USE_LOCAL_OLLAMA = settings.USE_LOCAL_OLLAMA
USE_PORTKEY_LOCAL = settings.USE_PORTKEY_LOCAL

# Portkey is optional. If the saved config slug is missing or the local Portkey proxy is not enabled,
# we should not crash the app. Fall back to direct Groq instead.
portkey_client = None
if USE_PORTKEY_LOCAL:
    try:
        portkey_client = Portkey(
            base_url=PORTKEY_LOCAL_BASE_URL,
            provider="ollama",
            custom_host=OLLAMA_BASE_URL,
        )
    except Exception as exc:
        logfire.warning(f"Local Portkey init failed; falling back to direct Groq: {exc}")
        portkey_client = None


def get_langchain_llm(feature: str = "rag"):
    """
    Returns a Portkey-backed ChatOpenAI — a drop-in for ChatGroq in LangChain nodes.

    Why ChatOpenAI and not ChatGroq:
      Portkey is a proxy. It exposes an OpenAI-compatible endpoint at PORTKEY_GATEWAY_URL.
      ChatGroq is hardwired to Groq's API and does not support routing through a proxy.
      ChatOpenAI supports base_url (points at Portkey) and default_headers (passes Portkey
      auth + config). The @rag/model-name format is Portkey-specific — Groq's own client
      does not understand it. You are still using Groq models; Portkey is just in the middle.
    """
    if USE_LOCAL_OLLAMA:
        return ChatOllama(
            model=settings.OLLAMA_MODEL_NAME,
            base_url=OLLAMA_BASE_URL,
            temperature=0,
        )

    if not USE_PORTKEY_LOCAL:
        return ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
            temperature=0,
        )

    return ChatOpenAI(
        api_key="local",
        base_url=PORTKEY_LOCAL_BASE_URL,
        model=settings.OLLAMA_MODEL_NAME,
        temperature=0,
        default_headers={
            "x-portkey-provider": "ollama",
            "x-portkey-custom-host": OLLAMA_BASE_URL,
        }
    )


def extract_cache_status(response) -> str:
    """
    Pull x-portkey-cache-status from the Portkey native client response headers.
    Tries multiple attribute paths defensively — returns 'MISS' if not found.
    """
    for attr in ("_raw_response", "_response", "_http_response"):
        raw = getattr(response, attr, None)
        if raw is not None:
            status = getattr(raw, "headers", {}).get("x-portkey-cache-status", "")
            if status:
                return status.upper()
    return "MISS"