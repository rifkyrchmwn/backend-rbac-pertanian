from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from app.extensions import db
from app.models.produk_model import ProdukPertanian
from app.schemas.produk_schema import ProdukSchema
from app.services.audit_service import record_audit_log
from app.utils.rbac import role_required

produk_bp = Blueprint("produk", __name__, url_prefix="/api/v1/produk")
produk_schema = ProdukSchema()


@produk_bp.get("")
@jwt_required()
def list_produk():
    page = max(1, request.args.get("page", default=1, type=int))
    page_size = min(100, max(1, request.args.get("page_size", default=10, type=int)))
    kategori = request.args.get("kategori", type=str)
    search = request.args.get("search", type=str)

    query = ProdukPertanian.query
    if kategori:
        query = query.filter(ProdukPertanian.kategori.ilike(f"%{kategori.strip()}%"))
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            (ProdukPertanian.nama_produk.ilike(term))
            | (ProdukPertanian.asal_daerah.ilike(term))
        )

    paginated = query.order_by(ProdukPertanian.id.desc()).paginate(
        page=page,
        per_page=page_size,
        error_out=False,
    )

    return jsonify({
        "data": [item.to_dict() for item in paginated.items],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": paginated.total,
            "total_pages": max(1, paginated.pages),
        },
    }), 200


@produk_bp.get("/<int:produk_id>")
@jwt_required()
def detail_produk(produk_id: int):
    produk = db.session.get(ProdukPertanian, produk_id)
    if not produk:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": f"Produk dengan ID {produk_id} tidak ditemukan.",
            }
        }), 404

    return jsonify({"data": produk.to_dict()}), 200


@produk_bp.post("")
@jwt_required()
@role_required("admin")
def create_produk():
    payload = produk_schema.load(request.get_json(silent=True) or {})
    claims = get_jwt()
    user_id = get_jwt_identity()

    produk = ProdukPertanian(**payload)
    db.session.add(produk)
    db.session.commit()

    record_audit_log(
        action="CREATE",
        resource="produk_pertanian",
        actor_role=claims.get("role", "admin"),
        actor_id=int(user_id) if user_id is not None else None,
        actor_username=claims.get("username"),
        status="SUCCESS",
        detail={"produk_id": produk.id, "data": produk.to_dict()},
        ip_address=request.remote_addr or "-",
    )

    return jsonify({
        "message": "Produk pertanian berhasil ditambahkan.",
        "data": produk.to_dict(),
    }), 201


@produk_bp.put("/<int:produk_id>")
@jwt_required()
@role_required("admin")
def update_produk(produk_id: int):
    produk = db.session.get(ProdukPertanian, produk_id)
    if not produk:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": f"Produk dengan ID {produk_id} tidak ditemukan.",
            }
        }), 404

    raw_data = request.get_json(silent=True)
    if not isinstance(raw_data, dict) or not raw_data:
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Minimal satu field produk harus dikirim untuk pembaruan.",
            }
        }), 422

    payload = produk_schema.load(raw_data, partial=True)
    claims = get_jwt()
    user_id = get_jwt_identity()

    for key, val in payload.items():
        setattr(produk, key, val)
    db.session.commit()

    record_audit_log(
        action="UPDATE",
        resource="produk_pertanian",
        actor_role=claims.get("role", "admin"),
        actor_id=int(user_id) if user_id is not None else None,
        actor_username=claims.get("username"),
        status="SUCCESS",
        detail={"produk_id": produk.id, "updated_fields": payload},
        ip_address=request.remote_addr or "-",
    )

    return jsonify({
        "message": "Data produk pertanian berhasil diperbarui.",
        "data": produk.to_dict(),
    }), 200


@produk_bp.delete("/<int:produk_id>")
@jwt_required()
@role_required("admin")
def delete_produk(produk_id: int):
    produk = db.session.get(ProdukPertanian, produk_id)
    if not produk:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": f"Produk dengan ID {produk_id} tidak ditemukan.",
            }
        }), 404

    claims = get_jwt()
    user_id = get_jwt_identity()
    snapshot = produk.to_dict()

    db.session.delete(produk)
    db.session.commit()

    record_audit_log(
        action="DELETE",
        resource="produk_pertanian",
        actor_role=claims.get("role", "admin"),
        actor_id=int(user_id) if user_id is not None else None,
        actor_username=claims.get("username"),
        status="SUCCESS",
        detail={"produk_id": produk_id, "deleted_data": snapshot},
        ip_address=request.remote_addr or "-",
    )

    return jsonify({
        "message": "Produk pertanian berhasil dihapus.",
        "deleted_id": produk_id,
    }), 200
