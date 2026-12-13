from portkey_ai import Portkey

portkey = Portkey(
    base_url="http://localhost:8787/v1",   # Local Gateway
    provider="ollama",
    custom_host="http://host.docker.internal:11434/"    # Your Ollama instance
)

response = portkey.chat.completions.create(
    model="mistral:7b",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)  
