from __future__ import annotations

import threading
from typing import Dict, List, Any

from .hybrid import HybridRetriever
from .reranker import Reranker
from .prompt_builder import PromptBuilder

DEFAULT_RETRIEVAL_TOP_K = 20
DEFAULT_RERANK_TOP_K = 5

class Retriever:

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
        self.hybrid_retriever = HybridRetriever()
        self.reranker = Reranker()
        self.prompt_builder = PromptBuilder()
        self._initialized = True

    def get_statistics(self) -> Dict[str, Any]:
        return {
            "hybrid_retriever":self.hybrid_retriever.get_statistics(),
            "reranker":self.reranker.get_statistics(),
            "default_retrieval_top_k":DEFAULT_RETRIEVAL_TOP_K,
            "default_rerank_top_k":DEFAULT_RERANK_TOP_K
        }

    def retrieve_chunks(self,query: str,top_k: int = DEFAULT_RETRIEVAL_TOP_K) -> List[Dict]:
        return self.hybrid_retriever.retrieve(
            query=query,
            top_k=top_k
        )

    def rerank_chunks(self,query: str,documents: List[Dict],top_k: int = DEFAULT_RERANK_TOP_K) -> List[Dict]:
        if not documents:
            return []
        return self.reranker.rerank_top_k(query=query,documents=documents,top_k=top_k)

    def build_prompt(self,query: str,documents: List[Dict]) -> str:
        return self.prompt_builder.build_prompt(
            query=query,
            documents=documents
        )

    def retrieve(self,query: str,retrieval_top_k: int = DEFAULT_RETRIEVAL_TOP_K,rerank_top_k: int = DEFAULT_RERANK_TOP_K) -> Dict[str, Any]:

        retrieved_chunks = self.retrieve_chunks(
            query=query,
            top_k=retrieval_top_k
        )
        reranked_chunks = self.rerank_chunks(
            query=query,
            documents=retrieved_chunks,
            top_k=rerank_top_k
        )
        prompt = self.build_prompt(
            query=query,
            documents=reranked_chunks
        )
        return {
            "query": query,
            "retrieved_chunks": retrieved_chunks,
            "reranked_chunks": reranked_chunks,
            "prompt": prompt
        }

    def ask(self,query: str,retrieval_top_k: int = DEFAULT_RETRIEVAL_TOP_K,
        rerank_top_k: int = DEFAULT_RERANK_TOP_K
    ) -> Dict[str, Any]:

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")
        return self.retrieve(
            query=query,
            retrieval_top_k=retrieval_top_k,
            rerank_top_k=rerank_top_k
        )


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    retriever = Retriever()

    query = (
        "Can an employer terminate an employee "
        "without notice?"
    )

    result = retriever.ask(query)

    print("\n")
    print("=" * 80)
    print("QUERY")
    print("=" * 80)
    print(result["query"])

    print("\n")
    print("=" * 80)
    print("RETRIEVED CHUNKS")
    print("=" * 80)

    for index, chunk in enumerate(
        result["retrieved_chunks"],
        start=1
    ):

        print(f"\nChunk {index}")

        print(
            f"Chunk ID : "
            f"{chunk.get('chunk_id')}"
        )

        print(
            f"Hybrid Score : "
            f"{chunk.get('score', 0):.4f}"
        )

        print(
            chunk.get("text", "")[:200]
        )

    print("\n")
    print("=" * 80)
    print("RERANKED CHUNKS")
    print("=" * 80)

    for index, chunk in enumerate(
        result["reranked_chunks"],
        start=1
    ):

        print(f"\nRank {index}")

        print(
            f"Chunk ID : "
            f"{chunk.get('chunk_id')}"
        )

        print(
            f"Reranker Score : "
            f"{chunk.get('reranker_score', 0):.4f}"
        )

        print(
            chunk.get("text", "")[:200]
        )

    print("\n")
    print("=" * 80)
    print("GENERATED PROMPT")
    print("=" * 80)

    print(result["prompt"])

    print("\n")
    print("=" * 80)
    print("PIPELINE STATISTICS")
    print("=" * 80)

    stats = retriever.get_statistics()

    for key, value in stats.items():

        print(f"{key}: {value}")