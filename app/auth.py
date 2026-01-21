from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import jwt
from flask import Blueprint, current_app, jsonify, request, g
from werkzeug.security import check_password_hash, generate_password_hash

from . import db
from .models import User

auth_bp = Blueprint("auth", __name__)


def _generate_token(user: User) -> str:
    payload = {
        "sub": user.id,
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=8),
        "iat": datetime.now(timezone.utc),
    }
    secret = current_app.config["JWT_SECRET_KEY"]
    token = jwt.encode(payload, secret, algorithm="HS256")
    # In PyJWT >= 2, encode returns str; in older versions, bytes
    if isinstance(token, bytes):
        token = token.decode("utf-8")
    return token


def _decode_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        secret = current_app.config["JWT_SECRET_KEY"]
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def jwt_required(roles: Optional[list[str]] = None):
    """Decorator to protect routes with JWT and optional role-based access."""

    def decorator(fn):
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return (
                    jsonify(
                        {
                            "error": "Unauthorized",
                            "message": "Missing or invalid Authorization header",
                        }
                    ),
                    401,
                )
            token = auth_header.split(" ", 1)[1].strip()
            payload = _decode_token(token)
            if not payload:
                return jsonify({"error": "Unauthorized", "message": "Invalid token"}), 401

            user_id = payload.get("sub")
            if not user_id:
                return jsonify({"error": "Unauthorized", "message": "Invalid token"}), 401

            user = User.query.get(user_id)
            if not user:
                return jsonify({"error": "Unauthorized", "message": "User not found"}), 401

            if roles and user.role not in roles:
                return jsonify({"error": "Forbidden", "message": "Access denied"}), 403

            g.current_user = user
            return fn(*args, **kwargs)

        # Preserve function name for Flask routing
        wrapper.__name__ = fn.__name__
        return wrapper

    return decorator


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    role = (data.get("role") or "applicant").strip().lower()

    if not name or not email or not password:
        return (
            jsonify(
                {
                    "error": "Bad Request",
                    "message": "name, email and password are required",
                }
            ),
            400,
        )

    if role not in {"applicant", "recruiter", "admin"}:
        return (
            jsonify(
                {
                    "error": "Bad Request",
                    "message": "role must be one of: applicant, recruiter, admin",
                }
            ),
            400,
        )

    existing = User.query.filter_by(email=email).first()
    if existing:
        return (
            jsonify({"error": "Conflict", "message": "Email already registered"}),
            409,
        )

    password_hash = generate_password_hash(password)
    user = User(name=name, email=email, password_hash=password_hash, role=role)
    db.session.add(user)
    db.session.commit()

    token = _generate_token(user)
    return jsonify({"user": user.to_dict(), "token": token}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return (
            jsonify(
                {
                    "error": "Bad Request",
                    "message": "email and password are required",
                }
            ),
            400,
        )

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return (
            jsonify(
                {
                    "error": "Unauthorized",
                    "message": "Invalid email or password",
                }
            ),
            401,
        )

    token = _generate_token(user)
    return jsonify({"user": user.to_dict(), "token": token}), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user: User = g.current_user
    return jsonify({"user": user.to_dict()}), 200


