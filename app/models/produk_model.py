from datetime import datetime, timezone
from app.extensions import db


class ProdukPertanian(db.Model):
    """Model katalog produk UMKM pertanian pada tabel produk_pertanian."""

    __tablename__ = "produk_pertanian"

    id = db.Column(db.Integer, primary_key=True)
    nama_produk = db.Column(db.String(120), nullable=False)
    kategori = db.Column(db.String(60), nullable=False)
    harga = db.Column(db.Integer, nullable=False)
    stok = db.Column(db.Integer, nullable=False, default=0)
    asal_daerah = db.Column(db.String(100), nullable=False)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    def to_dict(self) -> dict:
        """Konversi record produk menjadi dictionary siap serialisasi JSON."""
        return {
            "id": self.id,
            "nama_produk": self.nama_produk,
            "kategori": self.kategori,
            "harga": self.harga,
            "stok": self.stok,
            "asal_daerah": self.asal_daerah,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
