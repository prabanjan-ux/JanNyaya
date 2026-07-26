from __future__ import annotations

import os
import threading
from typing import Dict, Any

from dotenv import load_dotenv

from llama_index.llms.google_genai import GoogleGenAI

load_dotenv()

MODEL_NAME = "models/gemini-3.5-flash-lite"

class LLMService:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):

        if hasattr(self, "_initialized"):
            return
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found.")

        self.llm = GoogleGenAI(model=MODEL_NAME,api_key=api_key,temperature=0.2)
        self._initialized = True

    def generate(self,prompt: str) -> str:

        response = self.llm.complete(prompt)
        return response.text.strip()

    def ask(self,retrieval_result: Dict[str, Any]) -> Dict[str, Any]:

        answer = self.generate(retrieval_result["prompt"])
        return {
            "question":retrieval_result["query"],
            "answer":answer,
            "sources":retrieval_result["reranked_chunks"]
        }

    def get_statistics(self):
        return {
            "provider": "Gemini",
            "framework": "LlamaIndex",
            "model": MODEL_NAME
        }


if __name__ == "__main__":

    llm = LLMService()

    prompt = """
    Explain what anticipatory bail means
    in simple English.
    """

    response = llm.generate(prompt)

    print(response)