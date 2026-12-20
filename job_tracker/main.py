from flask import Blueprint, jsonify, g, request
from datetime import timezone
from .models import User
from .extensions import db
from .security import require_auth
from sqlalchemy.exc import IntegrityError

bp = Blueprint("main", __name__)


@bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200

@bp.route("/profile", methods=["GET"])
@require_auth
def profile():
    user = db.session.get(User, g.user_id)

    if user is None:
        return jsonify({
            "code": "UNAUTHORIZED",
            "message": "User not found."
        }), 401

    created_at = user.created_at

    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    return jsonify({
        "user": {
            "id": user.id,
            "email": user.email,
            "created_at": created_at.astimezone(
                timezone.utc
            ).isoformat().replace("+00:00", "Z")
        }
    }), 200

@bp.route("/profile", methods=["PATCH"])
@require_auth
def update_profile():
    user = db.session.get(User, g.user_id)

    if user is None:
        return jsonify({
            "code": "UNAUTHORIZED",
            "message": "User not found."
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Request body must be a JSON object."
        }), 400

    unsupported_fields = set(data.keys()) - {"email"}

    if unsupported_fields:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Unsupported fields: " + ", ".join(
                sorted(unsupported_fields)
            )
        }), 400

    email = data.get("email")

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

    existing_user = User.query.filter(
        User.email == email,
        User.id != user.id
    ).first()

    if existing_user:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Email is already in use."
        }), 400

    user.email = email

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()

        if User.query.filter(
            User.email == email,
            User.id != g.user_id
        ).first():
            return jsonify({
                "code": "VALIDATION_ERROR",
                "message": "Email is already in use."
            }), 400

        raise

    created_at = user.created_at

    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    return jsonify({
        "user": {
            "id": user.id,
            "email": user.email,
            "created_at": created_at.astimezone(
                timezone.utc
            ).isoformat().replace("+00:00", "Z")
        }
    }), 200
    
@bp.route("/admin/stats", methods=["GET"])
@require_auth
def admin_stats():
    user = db.session.get(User, g.user_id)

    if user is None:
        return jsonify({
            "code": "UNAUTHORIZED",
            "message": "User not found."
        }), 401

    if user.role != "admin":
        return jsonify({
            "code": "FORBIDDEN",
            "message": "Admin access required."
        }), 403

    total_users = User.query.count()

    return jsonify({
        "total_users": total_users
    }), 200