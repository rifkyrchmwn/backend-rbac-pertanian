from datetime import datetime, timezone
from app import extensions


def _get_audit_collection():
    if extensions.mongo_db is None:
        raise RuntimeError("Koneksi MongoDB belum diinisialisasi.")
    return extensions.mongo_db["audit_logs"]


def record_audit_log(
    action: str,
    resource: str,
    actor_role: str,
    actor_id: int | str | None = None,
    actor_username: str | None = None,
    actor_email: str | None = None,
    status: str = "SUCCESS",
    detail: dict | None = None,
    ip_address: str = "-",
) -> dict:
    """Simpan catatan aktivitas ke koleksi audit_logs di MongoDB."""
    collection = _get_audit_collection()
    doc = {
        "actor_id": actor_id,
        "actor_username": actor_username,
        "actor_email": actor_email,
        "actor_role": actor_role,
        "action": action,
        "resource": resource,
        "status": status,
        "detail": detail or {},
        "ip_address": ip_address,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    result = collection.insert_one(doc)
    doc["id"] = str(result.inserted_id)
    doc.pop("_id", None)
    return doc


def list_audit_logs(
    page: int = 1,
    page_size: int = 20,
    action_filter: str | None = None,
) -> dict:
    """Ambil daftar audit_logs dari MongoDB diurutkan dari waktu terbaru."""
    collection = _get_audit_collection()
    query = {}
    if action_filter:
        query["action"] = action_filter.strip()

    total_items = collection.count_documents(query)
    skip = (page - 1) * page_size
    cursor = (
        collection.find(query)
        .sort([("timestamp", -1), ("_id", -1)])
        .skip(skip)
        .limit(page_size)
    )

    items = []
    for row in cursor:
        row["id"] = str(row.pop("_id"))
        items.append(row)

    total_pages = max(1, (total_items + page_size - 1) // page_size)
    return {
        "data": items,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": total_items,
            "total_pages": total_pages,
        },
    }
