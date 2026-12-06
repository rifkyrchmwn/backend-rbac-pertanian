from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.services.audit_service import list_audit_logs
from app.utils.rbac import role_required

audit_bp = Blueprint("audit", __name__, url_prefix="/api/v1/audit-logs")


@audit_bp.get("")
@jwt_required()
@role_required("admin")
def get_audit_logs():
    page = max(1, request.args.get("page", default=1, type=int))
    page_size = min(100, max(1, request.args.get("page_size", default=20, type=int)))
    action = request.args.get("action", type=str)

    result = list_audit_logs(
        page=page,
        page_size=page_size,
        action_filter=action,
    )
    return jsonify(result), 200
