import logfire
from groq import Groq
from langchain_ollama import ChatOllama
from app.agents.state import AgentState
from app.config import settings
from app.gateway import portkey_client, extract_cache_status


groq_client = Groq(api_key=settings.GROQ_API_KEY) if settings.GROQ_API_KEY else None
ollama_llm = ChatOllama(
    model=settings.OLLAMA_MODEL_NAME,
    base_url=settings.OLLAMA_BASE_URL,
    temperature=0,
) if settings.USE_LOCAL_OLLAMA else None


def generate_node(state: AgentState):
    """
    Synthesizes a response using both Documentation Context AND Conversation History.
    Uses the native Portkey client (not LangChain) so we can read the
    x-portkey-cache-status response header and surface Cache: Hit in the UI.
    """
    query = state["current_query"]

    history_str = ""
    for msg in state["messages"][:-1]:
        role = "User" if msg["role"] == "user" else "Assistant"
        history_str += f"{role}: {msg['content']}\n"

    user_msg = state["messages"][-1]["content"] if state["messages"] else ""

    if query == "CONVERSATIONAL":
        logfire.info("Generating conversational response using memory.")
        prompt = f"""
        You are a friendly and helpful Enterprise AI Assistant.
        Answer the user's latest message using the CONVERSATION HISTORY below.

        CONVERSATION HISTORY:
        {history_str}

        LATEST MESSAGE:
        "{user_msg}"
        """
    else:
        logfire.info("Generating technical RAG response.")
        max_context_chars = 25000
        full_context = ""

        for doc in state["documents"]:
            if len(full_context) + len(doc) < max_context_chars:
                full_context += doc + "\n\n"
            else:
                logfire.warning("Context truncated to fit Groq TPM limits.")
                break

        prompt = f"""
        You are a Senior Technical Architect.
        Answer the question using the TECHNICAL CONTEXT provided.

        TECHNICAL CONTEXT:
        {full_context}

        CONVERSATION HISTORY:
        {history_str}

        USER QUESTION:
        "{user_msg}"
        """

    with logfire.span("✍️ LLM Synthesis"):
        try:
            # print("Prompt:", prompt)
            content = ""
            plan_update = state["plan"]
            status = "Response generated."
            local_portkey_client = portkey_client

            if local_portkey_client is not None:
                print("Entering Portkey client")
                try:
                    response = local_portkey_client.chat.completions.create(
                        model="mistral:7b",
                        messages=[{"role": "user", "content": prompt}],
                    )
                    print("Response:", response)
                    content = response.choices[0].message.content
                    cache_status = extract_cache_status(response)
                    is_cache_hit = cache_status == "HIT"

                    if is_cache_hit:
                        logfire.info("⚡ Gateway Cache Hit — response served from Portkey cache.")
                        plan_update = state["plan"] + ["Cache: Hit ⚡"]
                        status = "Cache hit — instant response."
                    else:
                        logfire.info("✅ Response synthesised via LLM.")
                        plan_update = state["plan"]
                        status = "Response generated."
                except Exception as exc:
                    logfire.warning(f"Portkey request failed; falling back to direct Groq: {exc}")
                    local_portkey_client = None

            if local_portkey_client is None:
                if ollama_llm is not None:
                    content = ollama_llm.invoke(prompt).content
                    logfire.info("✅ Response synthesised via local Ollama.")
                    plan_update = state["plan"]
                    status = "Response generated."
                elif groq_client is not None:
                    completion = groq_client.chat.completions.create(
                        model=settings.GROQ_MODEL,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.1,
                    )
                    content = completion.choices[0].message.content
                    logfire.info("✅ Response synthesised via direct Groq client.")
                    plan_update = state["plan"]
                    status = "Response generated."
                else:
                    raise RuntimeError("No LLM backend is configured: enable Ollama or provide a Groq key.")

            if not content:
                raise RuntimeError("LLM returned an empty response.")

            return {
                "final_answer": content,
                "status": status,
                "plan": plan_update,
                "messages": [{"role": "assistant", "content": content}]
            }

        except Exception as e:
            logfire.error(f"LLM Generation failed: {e}")
            raise e
