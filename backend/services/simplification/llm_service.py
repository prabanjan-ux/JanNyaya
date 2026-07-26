import json
import time
from typing import Any

from google import genai
from google.genai import types

from .config import LLMConfig


class LLMService:

    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: dict[str, Any],
    ) -> dict[str, Any]:

        prompt = f"{system_prompt}\n\n{user_prompt}"

        for attempt in range(LLMConfig.MAX_RETRIES):
            try:
                response = self.client.models.generate_content(
                    model=LLMConfig.MODEL_NAME,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=LLMConfig.TEMPERATURE,
                        top_p=LLMConfig.TOP_P,
                        top_k=LLMConfig.TOP_K,
                        max_output_tokens=LLMConfig.MAX_OUTPUT_TOKENS,
                        response_mime_type="application/json",
                        response_json_schema=response_schema,
                    ),
                )

                if not response.text:
                    raise RuntimeError("Gemini returned an empty response.")

                return json.loads(response.text)

            except json.JSONDecodeError as e:
                raise RuntimeError(f"Invalid JSON returned by Gemini: {e}")

            except Exception as e:
                if attempt == LLMConfig.MAX_RETRIES - 1:
                    raise RuntimeError(f"LLM generation failed: {e}")

                time.sleep(LLMConfig.RETRY_DELAY * (attempt + 1))