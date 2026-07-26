from __future__ import annotations

import os
import re
import pickle
import threading
from typing import Dict, List

from rank_bm25 import BM25Okapi

BM25_DIRECTORY = "storage/bm25"
BM25_INDEX_FILE = os.path.join(BM25_DIRECTORY,"bm25.pkl")

class BM25Service:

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
        self.bm25: BM25Okapi | None = None
        self.documents: List[List[str]] = []
        self.metadata_store: Dict[int, Dict] = {}
        self._initialized = True

    @staticmethod
    def tokenize(text: str) -> List[str]:
        return re.findall(r"\b\w+\b",text.lower())

    def is_empty(self) -> bool:
        return self.bm25 is None

    def total_documents(self) -> int:
        return len(self.documents)

    def get_statistics(self) -> Dict[str, object]:
        return {
            "total_documents": self.total_documents(),
            "is_empty": self.is_empty(),
            "index_type": "BM25Okapi"
        }

    def build_index(self,chunks: List[Dict]) -> None:

        if not chunks:
            return
        self.documents.clear()
        self.metadata_store.clear()
        for index, chunk in enumerate(chunks):
            text = chunk.get("text")
            if not text:
                continue
            tokens = self.tokenize(text)
            if not tokens:
                continue
            self.documents.append(tokens)
            self.metadata_store[index] = {
                "chunk_id": chunk.get("chunk_id"),
                "text": text,
                "metadata": chunk.get("metadata",{}),
                "classification": chunk.get("classification",{})
            }
        if self.documents:
            self.bm25 = BM25Okapi(self.documents)
        else:
            self.bm25 = None


    def search(self,query: str,top_k: int = 10) -> List[Dict]:

        if self.is_empty():
            return []
        if top_k <= 0:
            return []
        query_tokens = self.tokenize(query)
        if not query_tokens:
            return []
        scores = self.bm25.get_scores(query_tokens)
        ranked_results = sorted(enumerate(scores),key=lambda x: x[1],reverse=True)
        results = []
        for document_id, score in ranked_results:
            if score <= 0:
                continue
            metadata = self.metadata_store.get(document_id)
            if metadata is None:
                continue
            results.append(
                {
                    "document_id": document_id,
                    "score": float(score),
                    "chunk_id": metadata["chunk_id"],
                    "text": metadata["text"],
                    "metadata": metadata["metadata"],
                    "classification": metadata["classification"]
                }
            )
            if len(results) >= top_k:
                break

        return results


    def search_filtered(self,query: str,top_k: int = 10,min_score: float = 0.0) -> List[Dict]:
        results = self.search(query=query,top_k=top_k)
        return [result for result in results if result["score"] >= min_score]

    def get_document(self,document_id: int) -> Dict:

        return self.metadata_store.get(document_id,{})

    def save_index(self) -> None:

        os.makedirs(BM25_DIRECTORY,exist_ok=True)
        try:
            with open(BM25_INDEX_FILE,"wb") as file:
                pickle.dump({"documents": self.documents,"metadata": self.metadata_store},file)
        except Exception as e:
            raise RuntimeError( f"Failed to save BM25 index: {e}")

    def load_index(self) -> None:

        if not self.index_exists():
            return
        try:
            with open(BM25_INDEX_FILE,"rb") as file:
                data = pickle.load(file)
            self.documents = data["documents"]
            self.metadata_store = data["metadata"]
            self.bm25 = BM25Okapi(self.documents)
        except Exception as e:
            raise RuntimeError(f"Failed to load BM25 index: {e}")

    def index_exists(self) -> bool:

        return os.path.exists(BM25_INDEX_FILE)

    def clear(self) -> None:

        self.documents.clear()
        self.metadata_store.clear()
        self.bm25 = None

    def rebuild(self) -> None:

        self.clear()
        if self.index_exists():
            os.remove(BM25_INDEX_FILE)


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    sample_chunks = [

        {
            "chunk_id": "chunk_1",

            "text": (
                "This Employment Agreement is entered "
                "between the Employer and Employee."
            ),

            "metadata": {
                "document_type": "Employment Agreement"
            },

            "classification": {
                "legal_domain": "Employment"
            }
        },

        {
            "chunk_id": "chunk_2",

            "text": (
                "The Employee shall receive a salary "
                "of Rs. 50,000 every month."
            ),

            "metadata": {
                "document_type": "Employment Agreement"
            },

            "classification": {
                "legal_domain": "Employment"
            }
        },

        {
            "chunk_id": "chunk_3",

            "text": (
                "The agreement may be terminated "
                "by either party with one month's notice."
            ),

            "metadata": {
                "document_type": "Employment Agreement"
            },

            "classification": {
                "legal_domain": "Employment"
            }
        }

    ]

    bm25_service = BM25Service()

    bm25_service.clear()

    bm25_service.build_index(
        sample_chunks
    )

    print("\nStatistics:")

    print(
        bm25_service.get_statistics()
    )

    results = bm25_service.search(
        query="employee salary",
        top_k=2
    )

    print("\nSearch Results:\n")

    for result in results:

        print(
            f"Score     : {result['score']:.4f}"
        )

        print(
            f"Chunk ID  : {result['chunk_id']}"
        )

        print(
            f"Text      : {result['text']}"
        )

        print("-" * 60)

    bm25_service.save_index()

    bm25_service.load_index()