from flask import Flask, jsonify
from marshmallow import ValidationError
from pymongo.errors import PyMongoError
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException
from app.config import Config
from app.extensions import db, init_mongo, jwt


def create_app(config_override: dict | None = None) -> Flask:
    """Factory function untuk inisialisasi aplikasi Flask beserta seluruh ekstensi."""
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_override:
        app.config.update(config_override)

    app.url_map.strict_slashes = False

    db.init_app(app)
    jwt.init_app(app)
    init_mongo(app)

    # Custom JWT Error Handlers (401 Unauthorized)
    @jwt.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({
            "error": {
                "code": "UNAUTHORIZED",
                "message": "Token autentikasi tidak ditemukan pada header Authorization.",
                "details": reason,
            }
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({
            "error": {
                "code": "UNAUTHORIZED",
                "message": "Format atau signature token JWT tidak valid.",
                "details": reason,
            }
        }), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "error": {
                "code": "UNAUTHORIZED",
                "message": "Token JWT telah kedaluwarsa. Silakan login kembali.",
            }
        }), 401

    # Global Error Handlers
    @app.errorhandler(ValidationError)
    def handle_validation_error(err):
        return jsonify({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Data input tidak memenuhi skema validasi.",
                "details": err.messages,
            }
        }), 422

    @app.errorhandler(PyMongoError)
    def handle_mongo_error(err):
        return jsonify({
            "error": {
                "code": "DATABASE_ERROR",
                "message": "Gagal memproses operasi pada basis data audit MongoDB.",
            }
        }), 500

    @app.errorhandler(SQLAlchemyError)
    def handle_sqlalchemy_error(err):
        db.session.rollback()
        return jsonify({
            "error": {
                "code": "DATABASE_ERROR",
                "message": "Gagal memproses operasi pada basis data MySQL.",
            }
        }), 500

    @app.errorhandler(404)
    def handle_not_found(err):
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "Endpoint atau resource tidak ditemukan.",
            }
        }), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(err):
        return jsonify({
            "error": {
                "code": "METHOD_NOT_ALLOWED",
                "message": "Metode HTTP tidak diizinkan untuk endpoint ini.",
            }
        }), 405

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        if isinstance(err, HTTPException):
            return jsonify({
                "error": {
                    "code": err.name.upper().replace(" ", "_"),
                    "message": err.description,
                }
            }), err.code
        return jsonify({
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "Terjadi kesalahan internal pada server.",
            }
        }), 500

    # Import model agar terdaftar pada metadata SQLAlchemy
    from app.models.produk_model import ProdukPertanian  # noqa: F401
    from app.models.user_model import User  # noqa: F401

    # Registrasi Blueprint
    from app.routes.audit_routes import audit_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.produk_routes import produk_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(produk_bp)
    app.register_blueprint(audit_bp)

    @app.get("/")
    def health_check():
        return jsonify({
            "status": "ok",
            "service": "REST API Katalog Produk UMKM Pertanian (RBAC + Audit Log)",
        }), 200

    app.extensions["tables_initialized"] = False
    with app.app_context():
        try:
            db.create_all()
            app.extensions["tables_initialized"] = True
        except SQLAlchemyError as exc:
            app.logger.warning(
                "Tabel database belum dapat dibuat saat inisialisasi (%s). "
                "Akan dicoba kembali pada request pertama.",
                exc,
            )

    @app.before_request
    def ensure_tables_initialized():
        if not app.extensions.get("tables_initialized"):
            db.create_all()
            app.extensions["tables_initialized"] = True

    return app
