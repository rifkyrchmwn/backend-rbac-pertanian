from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def role_required(*allowed_roles: str):
    """Decorator RBAC untuk membatasi akses endpoint berdasarkan klaim role JWT."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            user_role = claims.get("role")
            if user_role not in allowed_roles:
                return jsonify({
                    "error": {
                        "code": "FORBIDDEN",
                        "message": (
                            f"Akses ditolak. Peran '{user_role}' tidak memiliki izin "
                            "untuk mengakses resource ini."
                        ),
                    }
                }), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator
