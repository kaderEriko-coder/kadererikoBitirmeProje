import runpy
import sqlite3

db = sqlite3.connect("kasa.db")
ilk_acilis = db.execute(
    "SELECT name FROM sqlite_master WHERE name = 'hareket'"
).fetchone() is None

if ilk_acilis:
    with db:
        db.execute(
            "CREATE TABLE hareket "
            "(id INTEGER PRIMARY KEY, tarih TEXT, aciklama TEXT, tutar REAL)"
        )
        db.executemany(
            "INSERT INTO hareket (tarih, aciklama, tutar) VALUES (?, ?, ?)",
            [
                ("2026-12-01", "Burs / KYK - örnek", 3000),
                ("2026-12-05", "Özel ders - Öğrenci A", 1500),
                ("2026-12-10", "Barınma - yurt", -1000),
                ("2026-12-15", "Yemek", -800),
            ],
        )
db.close()

runpy.run_path("app.py", run_name="__main__")
