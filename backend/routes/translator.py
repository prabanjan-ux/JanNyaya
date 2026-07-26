from flask import Blueprint, request, jsonify

from services.translation.translator import translate_text_single

translate_bp = Blueprint("translate", __name__)


@translate_bp.route("/translate", methods=["POST"])
def translate():

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "message": "Request body is missing."
            }), 400

        text = data.get("text")
        language = data.get("language")

        if not text:
            return jsonify({
                "success": False,
                "message": "Text is required."
            }), 400

        if not language:
            return jsonify({
                "success": False,
                "message": "Language is required."
            }), 400

        translated_text = translate_text_single(
            text=text,
            language_name=language
        )

        return jsonify({
            "success": True,
            "language": language,
            "translated_text": translated_text
        }), 200

    except ValueError as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 400

    except Exception as e:
        return jsonify({
            "success": False,
            "message": "Translation failed.",
            "error": str(e)
        }), 500