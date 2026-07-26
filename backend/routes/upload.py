from __future__ import annotations

import logging
import uuid
from pathlib import Path
from typing import Tuple

from flask import Blueprint,request,jsonify
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from services.preprocessing.extraction import extract_text
from services.preprocessing.cleaning import clean_document
from services.preprocessing.chunking import chunk_document
from services.preprocessing.chunk_enrichment import enrich_document

from services.simplification.engine import SimplificationEngine

from services.retrieval.embeddings import EmbeddingService
from services.retrieval.dense import FaissService
from services.retrieval.sparse import BM25Service

from services.intelligence.processor import IntelligenceProcessor



logger = logging.getLogger(__name__)

upload_bp=Blueprint("upload",__name__)

UPLOAD_FOLDER = Path("storage/uploads")
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {
    "pdf",
    "docx",
    "txt",
    "png",
    "jpg",
    "jpeg",
    "bmp",
    "webp",
    "tiff",
}

# 20 MB
MAX_FILE_SIZE = 20 * 1024 * 1024

simplification_engine = SimplificationEngine()

embedding_service = EmbeddingService()
faiss_service=FaissService()
bm25_service=BM25Service()

processor = IntelligenceProcessor()

def allowed_file(filename: str) -> bool:

    if "." not in filename:
        return False
    extension = filename.rsplit(".", 1)[1].lower()

    return extension in ALLOWED_EXTENSIONS

def validate_file(file: FileStorage | None) -> tuple[bool, str]:

    if file is None:
        return False, "No file uploaded."
    if not file.filename:
        return False, "Invalid filename."
    if file.filename.strip() == "":
        return False, "No file selected."
    if not allowed_file(file.filename):
        return False, "Unsupported file type."
    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    if size > MAX_FILE_SIZE:
        return False, "File size exceeds 20 MB."

    return True, ""

def save_uploaded_file(file: FileStorage) -> Path:

    original_name = secure_filename(file.filename)
    extension = Path(original_name).suffix.lower()
    filename = f"{uuid.uuid4().hex}{extension}"
    destination = UPLOAD_FOLDER / filename
    file.save(destination)
    logger.info("Saved uploaded file: %s", destination)

    return destination

@upload_bp.route("/upload",methods=["POST"])
def upload_documents():
    try:
        file = request.files.get("file")
        valid,message=validate_file(file)
        if not valid:
            return jsonify({"success":False,"message":message}),400
        saved_file=save_uploaded_file(file)
        logger.info("Processing file:%s",saved_file)

        extracted_document=extract_text(saved_file)
        cleaned_document=clean_document(extracted_document)
        chunked_document=chunk_document(cleaned_document)
        enriched_document=enrich_document(chunked_document)
        result = processor.process(
            enriched_document["chunks"]
        )

        logger.info("Simplifying legal document...")

        simplification_result = (simplification_engine.simplify_document(enriched_document))

        embeddings=(embedding_service.generate_document_embeddings(enriched_document["chunks"]))

        logger.info("Building FAISS index...")
        faiss_service.clear()
        faiss_service.add_embeddings(embeddings)
        faiss_service.save_index()

        logger.info("Building BM25 index...")
        bm25_service.clear()
        bm25_service.build_index(enriched_document["chunks"])
        bm25_service.save_index()

        logger.info("Indexing completed successfully.")

        return jsonify({
            "success": True,
            "message": "Document processed successfully.",
            "document": {
                "file_name": enriched_document["file_name"],
                "file_type": enriched_document["file_type"],
                "document_title": chunked_document.get("document_title"),
                "legal_domain": enriched_document.get("legal_domain"),
            },
            "content": {
                "simplified_text": simplification_result["simplified_text"],
                "legal_terms": simplification_result["legal_terms"],
                "warnings": simplification_result["warnings"],
                "chunks": enriched_document["chunks"],
            },
            "statistics": cleaned_document["statistics"],
            "index": {
                "pages": enriched_document["total_pages"],
                "chunks": len(enriched_document["chunks"]),
                "faiss_vectors": faiss_service.total_vectors(),
                "bm25_documents": bm25_service.total_documents(),
            },
            "intelligence": result["intelligence"].model_dump(),
            "relationships": result["relationships"].model_dump(),
            "timeline": result["timeline"].model_dump(),
            "graph": result["graph"].model_dump(),
        }), 200
    except ValueError as e:
        logger.exception(e)
        return jsonify({
            "success":False,
            "message":str(e)
        }),400
    except Exception as e:
        logger.exception(e)
        return jsonify({
            "success":False,
            "message":"Internal Server Error",
            "error":str(e)
        }),500

    finally:
        try:
            if (
                    "saved_file" in locals()
                    and saved_file.exists()
            ):
                saved_file.unlink()
                logger.info("Temporary upload deleted.")
        except Exception as e:
            logger.warning("Failed to delete upload: %s",e)
