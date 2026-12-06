from marshmallow import Schema, fields, pre_load, validate


class UserRegisterSchema(Schema):
    """Skema validasi input registrasi pengguna baru."""

    username = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=50),
    )
    email = fields.Email(
        required=True,
        validate=validate.Length(max=120),
    )
    password = fields.Str(
        required=True,
        load_only=True,
        validate=validate.Length(min=6, max=128),
    )
    role = fields.Str(
        load_default="user",
        validate=validate.OneOf(["user", "admin"]),
    )

    @pre_load
    def normalize_fields(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        cleaned = dict(data)
        if isinstance(cleaned.get("username"), str):
            cleaned["username"] = cleaned["username"].strip()
        if isinstance(cleaned.get("email"), str):
            cleaned["email"] = cleaned["email"].strip().lower()
        if isinstance(cleaned.get("role"), str):
            cleaned["role"] = cleaned["role"].strip().lower()
        return cleaned


class UserLoginSchema(Schema):
    """Skema validasi input login pengguna."""

    email = fields.Email(required=True)
    password = fields.Str(
        required=True,
        load_only=True,
        validate=validate.Length(min=1),
    )

    @pre_load
    def normalize_email(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        cleaned = dict(data)
        if isinstance(cleaned.get("email"), str):
            cleaned["email"] = cleaned["email"].strip().lower()
        return cleaned
