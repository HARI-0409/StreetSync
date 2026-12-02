
from flask_cors import CORS
from pathlib import Path
from uuid import uuid4
from werkzeug.utils import secure_filename
from flask import Flask, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash

from database import init_db, get_db_connection

app = Flask(__name__)
CORS(app)

# Upload configuration
UPLOAD_FOLDER = Path(__file__).parent / "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
MAX_FILE_SIZE = 5 * 1024 * 1024


@app.route("/")
def home():
    return "Welcome to StreetSync Backend!"


@app.route("/api/health")
def health():
    return jsonify({
        "status": "success",
        "message": "StreetSync backend is running!"
    })


@app.route("/api/db-check")
def database_check():
    try:
        connection = get_db_connection()
        connection.execute("SELECT 1")
        connection.close()

        return jsonify({
            "status": "success",
            "message": "Database connected successfully!"
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Database connection failed."
        }), 500


# =========================================
# USER REGISTRATION
# =========================================

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "status": "error",
            "message": "Invalid JSON data."
        }), 400

    full_name = data.get("full_name", "").strip()
    email = data.get("email", "").strip().lower()
    phone = data.get("phone", "").strip()
    password = data.get("password", "")

    if not full_name or not email or not password:
        return jsonify({
            "status": "error",
            "message": "Name, email and password are required."
        }), 400

    if len(password) < 8:
        return jsonify({
            "status": "error",
            "message": "Password must contain at least 8 characters."
        }), 400

    password_hash = generate_password_hash(password)
    connection = get_db_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (full_name, email, phone, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (full_name, email, phone, password_hash)
        )

        connection.commit()

        return jsonify({
            "status": "success",
            "message": "Registration successful!"
        }), 201

    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            return jsonify({
                "status": "error",
                "message": "Email is already registered."
            }), 409

        return jsonify({
            "status": "error",
            "message": "Registration failed."
        }), 500

    finally:
        connection.close()


# =========================================
# USER LOGIN
# =========================================

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "status": "error",
            "message": "Invalid JSON data."
        }), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "status": "error",
            "message": "Email and password are required."
        }), 400

    connection = get_db_connection()

    try:
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user is None or not check_password_hash(
            user["password_hash"], password
        ):
            return jsonify({
                "status": "error",
                "message": "Invalid email or password."
            }), 401

        return jsonify({
            "status": "success",
            "message": "Login successful!",
            "user": {
                "id": user["id"],
                "full_name": user["full_name"],
                "email": user["email"]
            }
        }), 200

    finally:
        connection.close()


# =========================================
# SUBMIT A ROAD ISSUE
# =========================================

@app.route("/api/reports", methods=["POST"])
def create_report():

    user_id = request.form.get("user_id", type=int)

    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()
    severity = request.form.get("severity", "").strip()
    location = request.form.get("location", "").strip()
    description = request.form.get("description", "").strip()

    if not user_id:
        return jsonify({
            "status": "error",
            "message": "Please log in before submitting a report."
        }), 401

    if not all([title, category, severity, location, description]):
        return jsonify({
            "status": "error",
            "message": "Please complete all required fields."
        }), 400

    connection = get_db_connection()
    photo_filename = None

    try:
        # Verify that the user exists
        user = connection.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if user is None:
            return jsonify({
                "status": "error",
                "message": "User not found. Please log in again."
            }), 404

        # Validate optional photo
        photo = request.files.get("photo")

        if photo and photo.filename:
            original_name = secure_filename(photo.filename)

            extension = (
                original_name.rsplit(".", 1)[-1].lower()
                if "." in original_name else ""
            )

            if extension not in ALLOWED_EXTENSIONS:
                return jsonify({
                    "status": "error",
                    "message": "Only JPG and PNG images are allowed."
                }), 400

            photo.seek(0, 2)
            file_size = photo.tell()
            photo.seek(0)

            if file_size > MAX_FILE_SIZE:
                return jsonify({
                    "status": "error",
                    "message": "Photo must be smaller than 5 MB."
                }), 400

            UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

            photo_filename = f"{uuid4().hex}.{extension}"
            photo.save(UPLOAD_FOLDER / photo_filename)

        # Save report in database
        cursor = connection.execute(
            """
            INSERT INTO reports
            (
                user_id,
                title,
                category,
                severity,
                location,
                description,
                photo_filename
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                title,
                category,
                severity,
                location,
                description,
                photo_filename
            )
        )

        connection.commit()

        return jsonify({
            "status": "success",
            "message": "Road issue submitted successfully!",
            "report_id": cursor.lastrowid
        }), 201

    except Exception:
        connection.rollback()

        if photo_filename:
            (UPLOAD_FOLDER / photo_filename).unlink(missing_ok=True)

        return jsonify({
            "status": "error",
            "message": "Unable to save the report. Please try again."
        }), 500

    finally:
        connection.close()


# =========================================
# GET REPORTS FOR A PARTICULAR USER
# =========================================

@app.route("/api/reports/<int:user_id>", methods=["GET"])
def get_user_reports(user_id):

    connection = get_db_connection()

    try:
        reports = connection.execute(
            """
            SELECT *
            FROM reports
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user_id,)
        ).fetchall()

        return jsonify({
            "status": "success",
            "reports": [dict(report) for report in reports]
        }), 200

    finally:
        connection.close()


# =========================================
# START SERVER
# =========================================

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
