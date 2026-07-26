from dataclasses import dataclass


@dataclass(frozen=True)
class LLMConfig:
    MODEL_NAME: str = "gemini-3.5-flash-lite"
    TEMPERATURE: float = 0.2
    MAX_OUTPUT_TOKENS: int = 16384
    TOP_P: float = 0.9
    TOP_K: int = 40
    MAX_RETRIES: int = 3
    RETRY_DELAY: int = 2


LLM = LLMConfig()