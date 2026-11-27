from langchain_groq import ChatGroq
from app.core.config import settings


def get_llm(temperature: float = 0.1, json_mode: bool = True) -> ChatGroq:
    """Return a ChatGroq LLM instance."""
    if not settings.groq_api_key:
        raise ValueError("GROQ_API_KEY is not set in environment variables.")
    kwargs = {}
    if json_mode:
        kwargs["model_kwargs"] = {"response_format": {"type": "json_object"}}
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=temperature,
        max_tokens=16384,
        **kwargs,
    )
