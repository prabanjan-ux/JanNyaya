from __future__ import annotations

import logging

from flask import Blueprint, jsonify

from services.retrieval.embeddings import EmbeddingService
from services.retrieval.dense import FaissService
from services.retrieval.sparse import BM25Service
from services.retrieval.retriever import Retriever
from services.retrieval.llm import LLMService

logger = logging.getLogger(__name__)

health_bp = Blueprint("health", __name__)

embedding_service = EmbeddingService()
faiss_service = FaissService()
bm25_service = BM25Service()
retriever = Retriever()
llm_service = LLMService()


@health_bp.route("/health", methods=["GET"])
def health():

    try:

        response = {
            "success": True,
            "status": "healthy",

            "services": {

                "embedding": {
                    "status": "ready",
                    "model": embedding_service.MODEL_NAME,
                },

                "faiss": {
                    "status": (
                        "ready"
                        if not faiss_service.is_empty()
                        else "empty"
                    ),
                    "statistics": (
                        faiss_service.get_statistics()
                    ),
                },

                "bm25": {
                    "status": (
                        "ready"
                        if not bm25_service.is_empty()
                        else "empty"
                    ),
                    "statistics": (
                        bm25_service.get_statistics()
                    ),
                },

                "retriever": {
                    "status": "ready",
                    "statistics": (
                        retriever.get_statistics()
                    ),
                },

                "llm": {
                    "status": "ready",
                    "statistics": (
                        llm_service.get_statistics()
                    ),
                },
            },
        }

        return jsonify(response), 200

    except Exception as e:

        logger.exception(e)

        return jsonify(
            {
                "success": False,
                "status": "unhealthy",
                "message": "Health check failed.",
            }
        ), 500