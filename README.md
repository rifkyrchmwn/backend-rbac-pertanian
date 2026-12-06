# Backend REST API – Katalog Produk UMKM Pertanian (JWT, Marshmallow, RBAC & Audit Log)

**Nama:** Muchamad Rifky Rachmawan  
**NIM:** 1125102209  
**Program Studi:** Teknik Informatika – STIKOM PGRI Banyuwangi 

Proyek backend REST API berbasis **Flask** dengan arsitektur *polyglot persistence* (**MySQL** dan **MongoDB**) yang mengimplementasikan autentikasi **JWT**, validasi skema **Marshmallow**, kontrol akses berbasis peran (**RBAC**), serta pencatatan **Audit Log** otomatis.

---

## Arsitektur & Teknologi

* **Framework:** Python, Flask
* **Database Relasional (MySQL – `umkm_pertanian_db`):** Menyimpan tabel `users` (kredensial ter-hash dan atribut `role`) serta `produk_pertanian` melalui Flask-SQLAlchemy.
* **Database Non-Relasional (MongoDB – `audit_umkm_db`):** Menyimpan jejak aktivitas login (berhasil/gagal) dan operasi mutasi CRUD pada koleksi `audit_logs` melalui PyMongo.
* **Keamanan & Validasi:** `Werkzeug Security` (`generate_password_hash` & `check_password_hash`), `Marshmallow`, dan `Flask-JWT-Extended`.

---

## Cara Menjalankan Proyek

1. **Aktifkan Layanan Database:**
   * Nyalakan **MySQL** (Laragon) dan pastikan database `umkm_pertanian_db` sudah dibuat.
   * Nyalakan service **MongoDB** (`127.0.0.1:27017`).
2. **Konfigurasi Environment:**
   Buat file `.env` pada root proyek:
   ```env
   FLASK_APP=run.py
   FLASK_ENV=development
   SECRET_KEY=kunci_rahasia_flask
   JWT_SECRET_KEY=kunci_jwt_rahasia
   SQLALCHEMY_DATABASE_URI=mysql+pymysql://root:@127.0.0.1:3306/umkm_pertanian_db
   MONGO_URI=mongodb://127.0.0.1:27017/audit_umkm_db