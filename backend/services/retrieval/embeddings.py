from typing import List, Dict
import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingService:

    _instance = None
    _model = None

    MODEL_NAME="BAAI/bge-small-en-v1.5"
    BATCH_SIZE=32

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self,model_name: str = MODEL_NAME ,batch_size: int = BATCH_SIZE):
        self.batch_size = batch_size
        if self.__class__._model is None:
            try:
                self.__class__._model = SentenceTransformer(model_name)
            except Exception as e:
                raise RuntimeError(
                    f"Failed to load embedding model '{model_name}': {e}"
                )

    @property
    def model(self):
        return self.__class__._model

    def generate_query_embedding(self,query):
        try:
            return self.model.encode(query,convert_to_numpy=True,normalize_embeddings=True)
        except Exception as e:
            raise RuntimeError(f"Failed to generate query embedding: {e}")

    def generate_document_embeddings(self,chunks):

        if not chunks:
            return []

        try:
            texts = [chunk["text"] for chunk in chunks]
            embeddings = self.model.encode(texts,
                batch_size=self.batch_size,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False
            )
            results = []
            for chunk, embedding in zip(chunks, embeddings):
                results.append(
                    {
                        "chunk_id": chunk["chunk_id"],
                        "text": chunk["text"],
                        "embedding": embedding,
                        "metadata": chunk.get("metadata",{}),
                        "classification": chunk.get("classification",{})
                    }
                )

            return results

        except Exception as e:raise RuntimeError(f"Failed to generate document embeddings: {e}")
