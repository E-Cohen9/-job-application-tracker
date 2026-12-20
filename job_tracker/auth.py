from flask import Blueprint, request, jsonify, current_app
from datetime import datetime, timezone, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from .extensions import db
from .models import User
import jwt

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Request body must be a JSON object."
        }), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Email is required and must be a string."
        }), 400

    email = email.strip().lower()

    if not email:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Email cannot be empty."
        }), 400

    if not 5 <= len(email) <= 255:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Email must be between 5 and 255 characters."
        }), 400

    if (
        email.count("@") != 1
        or email.startswith("@")
        or email.endswith("@")
        or any(char.isspace() for char in email)
    ):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Email must be a valid email address."
        }), 400

    if not isinstance(password, str):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Password is required and must be a string."
        }), 400

    if not 8 <= len(password) <= 128:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Password must be between 8 and 128 characters."
        }), 400

    if not password.strip():
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Password cannot be empty or whitespace only."
        }), 400

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({
            "code": "DUPLICATE_EMAIL",
            "message": "Email is already registered."
        }), 409

    user = User(
        email=email,
        password_hash=generate_password_hash(password)
    )

    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()

        if User.query.filter_by(email=email).first():
            return jsonify({
                "code": "DUPLICATE_EMAIL",
                "message": "Email is already registered."
            }), 409

        raise

    created_at = user.created_at

    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    created_at = created_at.astimezone(timezone.utc)

    return jsonify({
        "user": {
            "id": user.id,
            "email": user.email,
            "created_at": created_at.isoformat().replace("+00:00", "Z")
        }
    }), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Request body must be a JSON object."
        }), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Email and password must be strings."
        }), 400

    email = email.strip().lower()

    user = User.query.filter_by(email=email).first()

    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({
            "code": "INVALID_CREDENTIALS",
            "message": "Invalid email or password."
        }), 401

    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(
            seconds=current_app.config["JWT_LIFETIME_SECONDS"]
        )
    }

    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm="HS256"
    )

    return jsonify({"token": token}), 200