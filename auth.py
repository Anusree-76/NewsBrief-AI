from flask import (
    Blueprint, request, jsonify,
    session, render_template, redirect, url_for
)
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from app.database import get_db_connection

auth = Blueprint("auth", __name__)


@auth.route("/login", methods=["GET"])
def login_page():
    if "user_id" in session:
        return redirect(url_for("main.home"))

    return render_template("login.html")


@auth.route("/register", methods=["GET"])
def register_page():
    if "user_id" in session:
        return redirect(url_for("main.home"))

    return render_template("register.html")


@auth.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({"error": "All fields are required."}), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters."
        }), 400

    hashed_password = generate_password_hash(password)
    connection = get_db_connection()

    try:
        connection.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed_password)
        )
        connection.commit()

        return jsonify({
            "success": True,
            "message": "Registration successful. Please log in."
        })

    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            return jsonify({"error": "Email already registered."}), 409

        return jsonify({"error": "Registration failed."}), 500

    finally:
        connection.close()


@auth.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Enter email and password."}), 400

    connection = get_db_connection()

    try:
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return jsonify({
                "success": True,
                "message": "Login successful."
            })

        return jsonify({"error": "Invalid email or password."}), 401

    finally:
        connection.close()


@auth.route("/logout", methods=["POST"])
def logout():
    session.clear()

    return redirect(url_for("auth.login_page"))