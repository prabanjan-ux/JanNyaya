from __future__ import annotations

import threading
from typing import Dict, List

from sentence_transformers import CrossEncoder

RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
DEFAULT_TOP_K = 5

class Reranker:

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
        self.model = CrossEncoder(RERANKER_MODEL)
        self._initialized = True

    def get_model_name(self) -> str:
        return RERANKER_MODEL

    def get_statistics(self) -> Dict[str, object]:
        return {

            "model": RERANKER_MODEL,
            "top_k": DEFAULT_TOP_K
        }

    def rerank(self,query: str,documents: List[Dict]) -> List[Dict]:

        if not documents:
            return []
        sentence_pairs = [(query,document["text"])
            for document in documents
        ]
        scores = self.model.predict(sentence_pairs)
        reranked_results = []
        for document, score in zip(documents,scores):
            reranked_document = document.copy()
            reranked_document["reranker_score"] = float(score)
            reranked_results.append(reranked_document)
        reranked_results.sort(
            key=lambda x: x[
                "reranker_score"
            ],reverse=True
        )

        return reranked_results


    def rerank_top_k(self,query: str,documents: List[Dict],top_k: int = DEFAULT_TOP_K) -> List[Dict]:

        if top_k <= 0:
            return []
        reranked = self.rerank(query=query,documents=documents)
        return reranked[:top_k]
    
    def print_statistics(self) -> None:

        stats = self.get_statistics()

        print("\n========== RERANKER ==========")
        print(f"Model      : {stats['model']}")
        print(f"Default K  : {stats['top_k']}")
        print("==============================\n")


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    query = "Can an employer terminate an employee without notice?"

    retrieved_documents = [

        {
            "chunk_id": "chunk_1",
            "text": (
                "The employer may terminate the employee "
                "without prior notice in cases of gross misconduct."
            ),
            "hybrid_score": 0.82,
            "metadata": {
                "document": "Employment Contract.pdf"
            },
            "classification": "employment_law"
        },

        {
            "chunk_id": "chunk_2",
            "text": (
                "Employees are entitled to annual leave "
                "according to company policy."
            ),
            "hybrid_score": 0.91,
            "metadata": {
                "document": "HR Policy.pdf"
            },
            "classification": "employment_law"
        },

        {
            "chunk_id": "chunk_3",
            "text": (
                "An employer generally must provide notice "
                "before termination unless misconduct is proven."
            ),
            "hybrid_score": 0.86,
            "metadata": {
                "document": "Labour Act.pdf"
            },
            "classification": "employment_law"
        }

    ]

    reranker = Reranker()

    reranker.print_statistics()

    print("Original Ranking\n")

    for document in retrieved_documents:

        print(
            f"{document['chunk_id']} | "
            f"Hybrid Score: {document['hybrid_score']:.4f}"
        )

    print("\nReranked Results\n")

    reranked = reranker.rerank_top_k(
        query=query,
        documents=retrieved_documents,
        top_k=3
    )

    for index, document in enumerate(reranked, start=1):

        print(f"Rank {index}")

        print(f"Chunk ID        : {document['chunk_id']}")

        print(
            f"Hybrid Score    : "
            f"{document['hybrid_score']:.4f}"
        )

        print(
            f"Reranker Score  : "
            f"{document['reranker_score']:.4f}"
        )

        print(
            f"Document        : "
            f"{document['metadata']['document']}"
        )

        print(
            f"Text            : "
            f"{document['text']}"
        )

        print("-" * 60)