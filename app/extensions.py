from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy
from pymongo import MongoClient

db = SQLAlchemy()
jwt = JWTManager()
mongo_client = None
mongo_db = None


def init_mongo(app):
    """Inisialisasi koneksi PyMongo berdasarkan konfigurasi MONGO_URI."""
    global mongo_client, mongo_db
    mongo_uri = app.config["MONGO_URI"]
    mongo_client = MongoClient(mongo_uri, serverSelectionTimeoutMS=3000)
    try:
        mongo_db = mongo_client.get_default_database()
    except Exception:
        mongo_db = mongo_client["audit_umkm_db"]
    return mongo_db
