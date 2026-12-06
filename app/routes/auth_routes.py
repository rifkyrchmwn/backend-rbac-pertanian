from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    get_jwt,
    get_jwt_identity,
    jwt_required,
)
from app.extensions import db
from app.models.user_model import User
from app.schemas.user_schema import UserLoginSchema, UserRegisterSchema
from app.services.audit_service import record_audit_log

auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")
register_schema = UserRegisterSchema()
login_schema = UserLoginSchema()


@auth_bp.post("/register")
def register():
    payload = register_schema.load(request.get_json(silent=True) or {})
    ip_addr = request.remote_addr or "-"

    existing_user = User.query.filter(
        (User.username == payload["username"]) | (User.email == payload["email"])
    ).first()
    if existing_user:
        record_audit_log(
            action="REGISTER_FAILED",
            resource="auth/register",
            actor_role="GUEST",
            actor_username=payload["username"],
            actor_email=payload["email"],
            status="FAILED",
            detail={"reason": "Username atau email sudah terdaftar"},
            ip_address=ip_addr,
        )
        return jsonify({
            "error": {
                "code": "CONFLICT",
                "message": "Username atau email sudah terdaftar.",
            }
        }), 409

    user = User(
        username=payload["username"],
        email=payload["email"],
        role=payload["role"],
    )
    user.set_password(payload["password"])
    db.session.add(user)
    db.session.commit()

    record_audit_log(
        action="REGISTER",
        resource="auth/register",
        actor_role=user.role,
        actor_id=user.id,
        actor_username=user.username,
        actor_email=user.email,
        status="SUCCESS",
        detail={"user_id": user.id, "role": user.role},
        ip_address=ip_addr,
    )

    return jsonify({
        "message": "Registrasi pengguna berhasil.",
        "data": user.to_dict(),
    }), 201


@auth_bp.post("/login")
def login():
    payload = login_schema.load(request.get_json(silent=True) or {})
    user = User.query.filter_by(email=payload["email"]).first()
    ip_addr = request.remote_addr or "-"

    if not user or not user.check_password(payload["password"]):
        record_audit_log(
            action="LOGIN_FAILED",
            resource="auth/login",
            actor_role=user.role if user else "GUEST",
            actor_id=user.id if user else None,
            actor_username=user.username if user else None,
            actor_email=payload["email"],
            status="FAILED",
            detail={"reason": "Email atau password tidak valid"},
            ip_address=ip_addr,
        )
        return jsonify({
            "error": {
                "code": "UNAUTHORIZED",
                "message": "Email atau password salah.",
            }
        }), 401

    additional_claims = {"role": user.role, "username": user.username}
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims=additional_claims,
    )

    record_audit_log(
        action="LOGIN_SUCCESS",
        resource="auth/login",
        actor_role=user.role,
        actor_id=user.id,
        actor_username=user.username,
        actor_email=user.email,
        status="SUCCESS",
        detail={"user_id": user.id},
        ip_address=ip_addr,
    )

    return jsonify({
        "message": "Login berhasil.",
        "access_token": access_token,
        "user": user.to_dict(),
    }), 200


@auth_bp.get("/profile")
@jwt_required()
def profile():
    user_id = get_jwt_identity()
    claims = get_jwt()
    return jsonify({
        "data": {
            "id": int(user_id),
            "username": claims.get("username"),
            "role": claims.get("role"),
        }
    }), 200
