from cores.settings import settings

client = settings.llm_client

def embed_text(text: str) -> list[float]:
    return client.embeddings.create(input=text, model=settings.model_name).data[0].embedding

