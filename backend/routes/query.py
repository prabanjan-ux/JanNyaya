from __future__ import annotations

import logging

from flask import Blueprint, request, jsonify

from services.retrieval.retriever import Retriever
from services.retrieval.dense import FaissService
from services.retrieval.sparse import BM25Service
from services.retrieval.llm import LLMService
logger = logging.getLogger(__name__)

query_bp = Blueprint("query", __name__)

retriever = Retriever()
llm_service = LLMService()

faiss_service = FaissService()
bm25_service = BM25Service()


def validate_query(data) -> tuple[bool, str]:

    if data is None:
        return False, "Request body is missing."

    query = data.get("query")

    if query is None:
        return False, "Query is required."

    if not isinstance(query, str):
        return False, "Query must be a string."

    if not query.strip():
        return False, "Query cannot be empty."

    return True, ""


@query_bp.route("/query", methods=["POST"])
def query_document():

    try:

        data = request.get_json(silent=True)

        valid, message = validate_query(data)

        if not valid:
            return jsonify(
                {
                    "success": False,
                    "message": message,
                }
            ), 400

        if (
            faiss_service.is_empty()
            or
            bm25_service.is_empty()
        ):
            return jsonify(
                {
                    "success": False,
                    "message": (
                        "No indexed document found. "
                        "Please upload a document first."
                    ),
                }
            ), 400

        query = data["query"].strip()

        logger.info("Received query: %s", query)

        retrieval_result = retriever.ask(query)

        logger.info(
            "Retrieved %d chunks and reranked %d chunks.",
            len(retrieval_result["retrieved_chunks"]),
            len(retrieval_result["reranked_chunks"]),
        )

        response = llm_service.ask(retrieval_result)

        logger.info("Answer generated successfully.")

        return jsonify(
            {
                "success": True,
                "question": response["question"],
                "answer": response["answer"],
                "sources": response["sources"],
                "retrieval": {
                    "retrieved_chunks": len(
                        retrieval_result["retrieved_chunks"]
                    ),
                    "reranked_chunks": len(
                        retrieval_result["reranked_chunks"]
                    ),
                },
            }
        ), 200

    except ValueError as e:

        logger.exception(e)

        return jsonify(
            {
                "success": False,
                "message": str(e),
            }
        ), 400

    except RuntimeError as e:

        logger.exception(e)

        return jsonify(
            {
                "success": False,
                "message": str(e),
            }
        ), 500

    except Exception as e:

        logger.exception(e)

        return jsonify(
            {
                "success": False,
                "message": "Internal Server Error",
            }
        ), 500