from __future__ import annotations

import os
import pickle
import threading
from typing import Dict, List

import faiss
import numpy as np

EMBEDDING_DIMENSION = 384  # BAAI/bge-small-en-v1.5

FAISS_DIRECTORY = "storage/faiss"

FAISS_INDEX_FILE = os.path.join(FAISS_DIRECTORY,"code.index")
FAISS_METADATA_FILE = os.path.join(FAISS_DIRECTORY,"metadata.pkl")

class FaissService:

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
        self.dimension = EMBEDDING_DIMENSION
        self.index = faiss.IndexFlatIP(self.dimension)
        self.metadata_store: Dict[int, Dict] = {}
        self._initialized = True

    def is_empty(self) -> bool:
        return self.index.ntotal == 0

    def total_vectors(self) -> int:
        return self.index.ntotal

    def get_dimension(self) -> int:
        return self.dimension

    def get_statistics(self) -> Dict:
        return {
            "dimension": self.dimension,
            "total_vectors": self.index.ntotal,
            "index_type": type(self.index).__name__,
            "is_empty": self.is_empty()
        }

    def add_embeddings(self,embeddings: List[Dict]) -> None:

        if not embeddings:
            return
        vectors = []
        valid_embeddings = []
        for item in embeddings:
            vector = item.get("embedding")
            if vector is None:
                continue
            vector = np.asarray(vector,dtype=np.float32)
            if vector.shape[0] != self.dimension:
                raise ValueError(
                    f"Expected embedding dimension "
                    f"{self.dimension}, "
                    f"got {vector.shape[0]}"
                )
            vectors.append(vector)
            valid_embeddings.append(item)

        if not vectors:
            return

        vectors = np.vstack(vectors)
        start_index = self.index.ntotal
        self.index.add(vectors)

        for offset, item in enumerate(valid_embeddings):
            vector_id = start_index + offset
            self.metadata_store[vector_id] = {
                "chunk_id": item["chunk_id"],
                "text": item["text"],
                "metadata": item.get("metadata",{}),
                "classification": item.get("classification",{})
            }

    def get_metadata(self,vector_id: int) -> Dict:
        return self.metadata_store.get(vector_id,{})

    def clear(self) -> None:
        self.index = faiss.IndexFlatIP(self.dimension)
        self.metadata_store = {}

    def search(self,query_embedding: np.ndarray,top_k: int = 10) -> List[Dict]:

        if self.is_empty():
            return []
        query_embedding = np.asarray(query_embedding,dtype=np.float32).reshape(1, -1)
        if query_embedding.shape[1] != self.dimension:
            raise ValueError(
                f"Expected embedding dimension "
                f"{self.dimension}, "
                f"got {query_embedding.shape[1]}"
            )
        top_k = min(top_k,self.index.ntotal)
        scores, indices = self.index.search(query_embedding,top_k)

        results = []

        for score, vector_id in zip(scores[0],indices[0]):
            if vector_id == -1:
                continue
            metadata = self.metadata_store.get(vector_id,{})
            results.append(
                {
                    "vector_id": int(vector_id),
                    "score": float(score),
                    "chunk_id": metadata.get("chunk_id"),
                    "text": metadata.get("text"),
                    "metadata": metadata.get("metadata",{}),
                    "classification": metadata.get("classification",{})
                }
            )
        return results

    def search_by_text(self,query: str,embedding_service,top_k: int = 10) -> List[Dict]:
        query_embedding = (embedding_service.generate_query_embedding(query))
        return self.search(query_embedding=query_embedding,top_k=top_k)


    def save_index(self) -> None:
        os.makedirs(FAISS_DIRECTORY,exist_ok=True)
        faiss.write_index(self.index, FAISS_INDEX_FILE)
        with open(FAISS_METADATA_FILE,"wb") as file:
            pickle.dump(self.metadata_store,file)
        print(f"FAISS index saved successfully.\n"
            f"Location: {FAISS_INDEX_FILE}"
        )

    def load_index(self) -> None:
        if not self.index_exists():
            print("No saved FAISS index found.")
            return
        self.index = faiss.read_index(FAISS_INDEX_FILE)
        with open(FAISS_METADATA_FILE,"rb") as file:
            self.metadata_store = pickle.load(file)
        print(
            f"FAISS index loaded successfully.\n"
            f"Vectors: {self.index.ntotal}"
        )

    def index_exists(self) -> bool:
        return (os.path.exists(FAISS_INDEX_FILE)
            and
            os.path.exists(FAISS_METADATA_FILE)
        )

    def rebuild(self) -> None:
        self.clear()
        if os.path.exists(FAISS_INDEX_FILE):
            os.remove(FAISS_INDEX_FILE)

        if os.path.exists(FAISS_METADATA_FILE):
            os.remove(FAISS_METADATA_FILE)

        print("FAISS index rebuilt successfully.")


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    from embeddings import EmbeddingService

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
        }
    ]

    embedding_service = EmbeddingService()

    embeddings = (
        embedding_service.generate_document_embeddings(
            sample_chunks
        )
    )

    faiss_service = FaissService()

    faiss_service.clear()

    faiss_service.add_embeddings(
        embeddings
    )

    print("\nStatistics:")
    print(
        faiss_service.get_statistics()
    )

    results = faiss_service.search_by_text(
        query="What salary will the employee receive?",
        embedding_service=embedding_service,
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

    faiss_service.save_index()

    faiss_service.load_index()