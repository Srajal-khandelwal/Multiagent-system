from langchain.chat_models import init_chat_model

from src.config import settings

# Timeout + bounded retries protect the app from hung or rate-limited
# upstream calls. All values are env-configurable via src/config.py.
llm = init_chat_model(
    model=settings.llm_model,
    model_provider=settings.llm_provider,
    temperature=settings.llm_temperature,
    timeout=settings.llm_timeout,
    max_retries=settings.llm_max_retries,
)
