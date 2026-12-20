from functools import wraps
from flask import request, jsonify, current_app, g
import jwt


def require_auth(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")

        if not authorization.startswith("Bearer "):
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "Missing or invalid authorization header."
            }), 401

        token = authorization[7:].strip()

        if not token:
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "Missing authentication token."
            }), 401

        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=["HS256"],
                options={"require": ["sub", "role", "exp"]}
            )

            g.user_id = int(payload["sub"])

        except jwt.ExpiredSignatureError:
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "Token has expired."
            }), 401

        except (jwt.InvalidTokenError, KeyError, ValueError, TypeError):
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "Invalid token."
            }), 401

        return func(*args, **kwargs)

    return wrapper