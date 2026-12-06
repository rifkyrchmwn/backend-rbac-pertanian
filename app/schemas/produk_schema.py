from marshmallow import Schema, fields, pre_load, validate


class ProdukSchema(Schema):
    """Skema validasi Marshmallow untuk data produk UMKM pertanian."""

    id = fields.Int(dump_only=True)
    nama_produk = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=120),
    )
    kategori = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=60),
    )
    harga = fields.Int(
        required=True,
        validate=validate.Range(min=1),
    )
    stok = fields.Int(
        required=True,
        validate=validate.Range(min=0),
    )
    asal_daerah = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100),
    )
    created_at = fields.DateTime(dump_only=True)

    @pre_load
    def normalize_strings(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        cleaned = dict(data)
        for key in ("nama_produk", "kategori", "asal_daerah"):
            if isinstance(cleaned.get(key), str):
                cleaned[key] = cleaned[key].strip()
        return cleaned
