import json
import logging
from typing import Optional

from google import genai
from google.genai import types

from .prompt_builder import RelationshipPromptBuilder

logger = logging.getLogger(__name__)


class RelationshipExtractor:

    def __init__(
        self,
        api_key: str,
        model_name: str = "gemini-2.5-flash-lite",
        temperature: float = 0.0,
    ):

        self.client = genai.Client(api_key=api_key)

        self.model_name = model_name

        self.generation_config = types.GenerateContentConfig(
            temperature=temperature,
            response_mime_type="application/json",
        )

    def extract(
        self,
        text: str,
        entities: list,
    ) -> Optional[str]:

        prompt = RelationshipPromptBuilder.build(
            text=text,
            entities=entities,
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=self.generation_config,
            )

            if not response.text:
                logger.warning("Gemini returned an empty response.")
                return None

            return response.text

        except Exception as e:

            logger.exception(
                "Relationship extraction failed: %s",
                e
            )

            return None