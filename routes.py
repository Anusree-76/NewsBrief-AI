import json
from functools import wraps
from flask import (
    Blueprint, render_template, request,
    jsonify, session, redirect, url_for
)

from app.services.textrank import generate_summary
from app.services.evaluator import evaluate_summary
from app.database import get_db_connection

main = Blueprint("main", __name__)

SUPPORTED_LANGUAGES = ["en", "te", "ta", "kn", "hi"]


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            if request.path == "/":
                return redirect(url_for("auth.login_page"))

            return jsonify({
                "error": "Please log in to continue.",
                "login_required": True
            }), 401

        return function(*args, **kwargs)

    return wrapper


@main.route("/")
def home():
    return render_template("index.html")
@main.route("/history")
@login_required
def history():
    connection = get_db_connection()

    summaries = connection.execute("""
        SELECT
            s.id,
            s.original_article,
            s.generated_summary,
            s.language,
            s.summary_length,
            s.created_at,
            e.rouge1,
            e.rouge2,
            e.rougeL
        FROM summaries s
        LEFT JOIN evaluations e
            ON e.id = (
                SELECT MAX(id)
                FROM evaluations
                WHERE summary_id = s.id
            )
        WHERE s.user_id = ?
        ORDER BY s.created_at DESC
    """, (session["user_id"],)).fetchall()

    connection.close()

    return render_template(
        "history.html",
        summaries=summaries
    )

@main.route("/history/delete/<int:summary_id>", methods=["POST"])
@login_required
def delete_summary(summary_id):
    connection = get_db_connection()

    try:
        summary = connection.execute("""
            SELECT id FROM summaries
            WHERE id = ? AND user_id = ?
        """, (summary_id, session["user_id"])).fetchone()

        if summary is None:
            return "Summary not found.", 404

        # Delete associated evaluations first
        connection.execute("""
            DELETE FROM evaluations
            WHERE summary_id = ?
        """, (summary_id,))

        # Delete the summary
        connection.execute("""
            DELETE FROM summaries
            WHERE id = ? AND user_id = ?
        """, (summary_id, session["user_id"]))

        connection.commit()

        return redirect(url_for("main.history"))

    except Exception:
        connection.rollback()
        return "Unable to delete summary.", 500

    finally:
        connection.close()


@main.route("/summarize", methods=["POST"])
@login_required
def summarize():
    try:
        data = request.get_json(silent=True) or {}

        article = data.get("article", "").strip()
        summary_length = data.get("summary_length", "medium")
        input_language = data.get("input_language", "en")

        if not article:
            return jsonify({"error": "Please enter a news article."}), 400

        if summary_length not in ["short", "medium", "long"]:
            return jsonify({"error": "Invalid summary length."}), 400

        if input_language not in SUPPORTED_LANGUAGES:
            return jsonify({"error": "Unsupported language selected."}), 400

        summary = generate_summary(article, summary_length)

        if not summary:
            return jsonify({"error": "Unable to generate summary."}), 400

        connection = get_db_connection()

        try:
            connection.execute("""
                INSERT INTO summaries (
                    user_id,
                    original_article,
                    generated_summary,
                    language,
                    summary_length
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                session["user_id"],
                article,
                summary,
                input_language,
                summary_length
            ))

            connection.commit()

        finally:
            connection.close()

        return jsonify({
            "success": True,
            "summary": summary,
            "input_language": input_language,
            "output_language": input_language
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500




@main.route("/evaluate", methods=["POST"])
@login_required
def evaluate():
    try:
        data = request.get_json(silent=True) or {}

        generated_summary = data.get("generated_summary", "").strip()
        reference_summary = data.get("reference_summary", "").strip()

        if not generated_summary or not reference_summary:
            return jsonify({
                "error": "Both generated and reference summaries are required."
            }), 400

        scores = evaluate_summary(
            generated_summary,
            reference_summary
        )

        connection = get_db_connection()

        try:
            saved_summary = connection.execute("""
                SELECT id FROM summaries
                WHERE user_id = ? AND generated_summary = ?
                ORDER BY id DESC
                LIMIT 1
            """, (
                session["user_id"],
                generated_summary
            )).fetchone()

            if saved_summary:
                connection.execute("""
                    INSERT INTO evaluations (
                        summary_id,
                        reference_summary,
                        rouge1,
                        rouge2,
                        rougeL
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    saved_summary["id"],
                    reference_summary,
                    json.dumps(scores["ROUGE1"]),
                    json.dumps(scores["ROUGE2"]),
                    json.dumps(scores["ROUGEL"])
                ))

                connection.commit()

        finally:
            connection.close()

        return jsonify({
            "success": True,
            "scores": scores
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500
