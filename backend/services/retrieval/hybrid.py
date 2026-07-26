from __future__ import annotations

from typing import Dict, List
import threading

from .embeddings import EmbeddingService
from .dense import FaissService
from .sparse import BM25Service

DEFAULT_TOP_K = 10
DENSE_WEIGHT = 0.6
SPARSE_WEIGHT = 0.4


class HybridRetriever:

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
        self.embedding_service = EmbeddingService()
        self.faiss_service = FaissService()
        self.bm25_service = BM25Service()
        self._initialized = True

    def dense_search(self,query: str,top_k: int = DEFAULT_TOP_K) -> List[Dict]:
        return self.faiss_service.search_by_text(query=query,embedding_service=self.embedding_service,top_k=top_k)

    def sparse_search(self,query: str,top_k: int = DEFAULT_TOP_K) -> List[Dict]:
        return self.bm25_service.search(query=query,top_k=top_k)

    def retrieve_candidates(self,query: str,top_k: int = DEFAULT_TOP_K) -> Dict[str, List[Dict]]:
        dense_results = self.dense_search(query=query,top_k=top_k)
        sparse_results = self.sparse_search(query=query,top_k=top_k)
        return {
            "dense": dense_results,
            "sparse": sparse_results
        }

    @staticmethod
    def normalize_scores(results: List[Dict]) -> List[Dict]:
        if not results:
            return results
        scores = [
            result["score"]
            for result in results
        ]
        minimum = min(scores)
        maximum = max(scores)
        if minimum == maximum:
            for result in results:
                result["normalized_score"] = 1.0
            return result
        for result in results:
            result["normalized_score"] = ((result["score"] - minimum)/(maximum - minimum))
        return results

    def merge_results(self,dense_results: List[Dict],sparse_results: List[Dict]) -> List[Dict]:
        dense_results = self.normalize_scores(dense_results)
        sparse_results = self.normalize_scores(sparse_results)
        merged = {}
        for result in dense_results:
            chunk_id = result["chunk_id"]
            merged[chunk_id] = {
                "chunk_id": chunk_id,
                "text": result["text"],
                "metadata": result["metadata"],
                "classification": result["classification"],
                "dense_score": result["normalized_score"],
                "sparse_score": 0.0
            }

        for result in sparse_results:
            chunk_id = result["chunk_id"]
            if chunk_id in merged:
                merged[chunk_id]["sparse_score"] = result["normalized_score"]
            else:
                merged[chunk_id] = {
                    "chunk_id": chunk_id,
                    "text": result["text"],
                    "metadata": result["metadata"],
                    "classification": result["classification"],
                    "dense_score": 0.0,
                    "sparse_score": result["normalized_score"]
                }

        final_results = []
        for document in merged.values():
            final_score = (DENSE_WEIGHT*document["dense_score"]+SPARSE_WEIGHT*document["sparse_score"])
            document["score"] = final_score
            final_results.append(document)
        final_results.sort(
            key=lambda x: x["score"],
            reverse=True
        )
        return final_results

    def retrieve(self,query: str,top_k: int = DEFAULT_TOP_K) -> List[Dict]:
        candidates = self.retrieve_candidates(query=query,top_k=top_k)
        merged_results = self.merge_results(
            dense_results=candidates["dense"],
            sparse_results=candidates["sparse"]
        )
        return merged_results[:top_k]


    def get_statistics(self) -> Dict[str, object]:
        return {
            "dense_retriever": self.faiss_service.get_statistics(),
            "sparse_retriever": self.bm25_service.get_statistics(),
            "dense_weight": DENSE_WEIGHT,
            "sparse_weight": SPARSE_WEIGHT
        }


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    hybrid = HybridRetriever()

    query = "What salary will the employee receive?"

    results = hybrid.retrieve(
        query=query,
        top_k=5
    )

    print("\nHybrid Retrieval Results\n")

    for result in results:

        print(
            f"Score      : {result['score']:.4f}"
        )

        print(
            f"Chunk ID   : {result['chunk_id']}"
        )

        print(
            f"Text       : {result['text']}"
        )

        print("-" * 60)

    print("\nStatistics:\n")

    print(
        hybrid.get_statistics()
    )