
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from database import get_db_connection
from dotenv import load_dotenv
load_dotenv()
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta
import os

app = Flask(__name__)

# Session configuration
app.secret_key = os.getenv("FLASK_SECRET_KEY", "learnix-development-secret")
app.permanent_session_lifetime = timedelta(days=7)

# Allow frontend communication
CORS(
    app,
    supports_credentials=True,
    resources={
        r"/*": {
            "origins": [
                "http://127.0.0.1:5500",
                "http://localhost:5500"
            ]
        }
    }
)

@app.route("/")
def home():
    return """
    <h1>Welcome to Learnix!</h1>
    <h2>Your Learning Community Starts Here.</h2>
    """

# Test database
@app.route("/test-db")
def test_db():
    try:
        connection = get_db_connection()
        connection.close()
        return "Learnix database connected successfully!"
    except Exception as e:
        return f"Database connection failed: {e}", 500

# User registration
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    full_name = data.get("full_name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not full_name or not email or not password:
        return jsonify({"message": "All fields are required"}), 400

    if len(password) < 8:
        return jsonify({"message": "Password must be at least 8 characters"}), 400

    password_hash = generate_password_hash(password)

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT user_id FROM users WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            return jsonify({"message": "Email already registered"}), 409

        cursor.execute(
            """
            INSERT INTO users (full_name, email, password_hash, role)
            VALUES (%s, %s, %s, %s)
            """,
            (full_name, email, password_hash, "student")
        )

        connection.commit()

        return jsonify({
            "message": "Welcome to Learnix! Registration successful."
        }), 201

    except Exception:
        if connection:
            connection.rollback()
        return jsonify({"message": "Registration failed"}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()

# User login
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"message": "Email and password are required"}), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT user_id, full_name, email, password_hash, role
            FROM users
            WHERE email = %s
            """,
            (email,)
        )

        user = cursor.fetchone()

        if not user or not check_password_hash(user["password_hash"], password):
            return jsonify({"message": "Invalid email or password"}), 401

        session.clear()
        session.permanent = True
        session["user_id"] = user["user_id"]

        return jsonify({
            "message": "Login successful!",
            "user": {
                "user_id": user["user_id"],
                "full_name": user["full_name"],
                "email": user["email"],
                "role": user["role"]
            }
        }), 200

    except Exception:
        return jsonify({"message": "Login failed"}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()

# Check logged-in user
@app.route("/me", methods=["GET"])
def current_user():
    if "user_id" not in session:
        return jsonify({"message": "Not logged in"}), 401

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT user_id, full_name, email, role
            FROM users
            WHERE user_id = %s
            """,
            (session["user_id"],)
        )

        user = cursor.fetchone()

        if not user:
            session.clear()
            return jsonify({"message": "User not found"}), 404

        return jsonify({"user": user}), 200

    except Exception:
        return jsonify({"message": "Could not retrieve user"}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()

# User logout
@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully!"}), 200


if __name__ == "__main__":
    app.run(debug=True)
