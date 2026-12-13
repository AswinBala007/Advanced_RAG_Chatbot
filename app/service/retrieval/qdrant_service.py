import logfire
from qdrant_client import QdrantClient
from qdrant_client.http import models
from app.config import settings
from app.service.retrieval.embeddings import embed_query


# Initialize Qdrant Client only when the endpoint is configured.
if settings.QDRANT_URL:
    client = QdrantClient(
        url=settings.QDRANT_URL,
        api_key=settings.QDRANT_API_KEY,
    )
else:
    client = None

def search_enterprise_knowledge(query: str, limit: int = 8):
    """
    Performs a high-precision search in the enterprise knowledge base.
    Uses the modern query_points interface.
    """
    try:
        if client is None:
            logfire.warning("Qdrant is not configured; returning empty results.")
            return []

        query_vector = embed_query(query)

        # Using query_points - the modern standard for Qdrant
        response = client.query_points(
            collection_name=settings.QDRANT_COLLECTION,
            query=query_vector,
            limit=limit,
            with_payload=True,
        )

        results = []
        for res in response.points:
            results.append({
                "content": res.payload.get("text", ""),
                "source": res.payload.get("source", "Unknown"),
                "score": res.score
            })
        
        return results
    
    except Exception as e:
        print(f"❌ Qdrant Search Failed: {e}")
        logfire.error(f"❌ Qdrant Search Failed: {e}")
        return []