# importIMG.py (bản tự tìm đường dẫn)
import os, mimetypes, csv, sys
import mysql.connector
from pathlib import Path

# ---------- CONFIG DB ----------
DB_CONFIG  = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "YOUR_MYSQL_PASSWORD",
    "database": "ROBOT_SYSTEM",
}
# --------------------------------

# Tự xác định thư mục của script (Bai4/imageDOWN)
HERE = Path(__file__).parent.resolve()

# CSV nằm cạnh script: Bai4/imageDOWN/ImageData.csv
CSV_FILE = HERE / "ImageData.csv"

# Ảnh trong CSV có path dạng Bai4/imageDOWN/robot_images/xxx.jpg
# -> BASE_DIR là gốc để ghép thành đường dẫn tuyệt đối
# (ở đây đặt là thư mục cha của Bai4)
BASE_DIR = HERE.parents[1]   # .../KTSQL

def full_path(img_path: str) -> str:
    p = img_path.replace("/", os.sep)
    if os.path.isabs(p):
        return p
    return str((BASE_DIR / p).resolve())

def detect_mime(path):
    mt, _ = mimetypes.guess_type(path)
    return mt or "image/jpeg"

def column_exists(cur, table_name: str, column_name: str, db_name: str):
    cur.execute("""
        SELECT 1
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND COLUMN_NAME = %s
        LIMIT 1
    """, (db_name, table_name, column_name))
    return cur.fetchone() is not None

def ensure_columns(conn):
    cur = conn.cursor()
    db_name = DB_CONFIG["database"]; table = "ImageData"
    if not column_exists(cur, table, "mime_type", db_name):
        cur.execute(f"ALTER TABLE {table} ADD COLUMN mime_type VARCHAR(50) NULL AFTER img_path")
    if not column_exists(cur, table, "image_blob", db_name):
        cur.execute(f"ALTER TABLE {table} ADD COLUMN image_blob LONGBLOB NULL AFTER mime_type")
    if not column_exists(cur, table, "file_size", db_name):
        cur.execute(f"ALTER TABLE {table} ADD COLUMN file_size INT UNSIGNED NULL AFTER image_blob")
    conn.commit(); cur.close()

def main():
    if not CSV_FILE.exists():
        print(f"[ERR] CSV not found: {CSV_FILE}")
        sys.exit(1)

    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    ensure_columns(conn)

    ok = fail = 0
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            try:
                img_id   = int(row["img_id"])
                img_path = row["img_path"]        # vd: Bai4/imageDOWN/robot_images/xxx.jpg
                fp = full_path(img_path)

                if not os.path.exists(fp):
                    print(f"[MISS] {img_id} not found: {fp}")
                    fail += 1
                    continue

                with open(fp, "rb") as imgf:
                    blob = imgf.read()
                mime = detect_mime(fp)
                size = len(blob)

                cur.execute("""
                    UPDATE ImageData
                    SET mime_type=%s, image_blob=%s, file_size=%s
                    WHERE img_id=%s
                """, (mime, blob, size, img_id))
                ok += 1
                if ok % 20 == 0:
                    conn.commit()
            except Exception as e:
                print(f"[ERR] img_id={row.get('img_id')} -> {e}")
                fail += 1

    conn.commit(); cur.close(); conn.close()
    print(f"Done. OK={ok}, FAIL={fail}")

if __name__ == "__main__":
    main()
