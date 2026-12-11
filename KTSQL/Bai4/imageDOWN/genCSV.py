# genCSV.py  (đặt trong Bai4/imageDOWN/)
import csv
from pathlib import Path
from datetime import datetime, timedelta
import random

# ======= CẤU HÌNH =======
# Kiểu path bạn muốn ghi vào CSV:
#   "project_full"   -> Bai4/imageDOWN/robot_images/xxx.jpg
#   "relative_images"-> robot_images/xxx.jpg
IMG_PATH_STYLE = "project_full"

ROBOTS = ["R1", "R2", "R3"]
CSV_OUT = "ImageData.csv"
BASE_TIME = datetime(2025, 9, 1, 8, 0, 0)
# ========================

# Thư mục imageDOWN (nơi file này nằm)
imageDOWN_dir = Path(__file__).parent.resolve()
# Thư mục chứa ảnh
images_dir = imageDOWN_dir / "robot_images"

# Xây prefix theo style
if IMG_PATH_STYLE == "project_full":
    # ví dụ: Bai4/imageDOWN/robot_images
    # project_full_path = .../Bai4/imageDOWN/robot_images
    # ta cần path dạng forward-slash tương đối từ thư mục Bai4
    # -> lấy tên 2 cấp cuối để tạo "Bai4/imageDOWN/robot_images"
    # (nếu bạn đổi tên thư mục, code vẫn tự tính)
    two_levels = "/".join(imageDOWN_dir.parts[-2:])  # "Bai4/imageDOWN"
    IMG_PREFIX = f"{two_levels}/robot_images"
elif IMG_PATH_STYLE == "relative_images":
    IMG_PREFIX = "robot_images"
else:
    raise SystemExit("IMG_PATH_STYLE must be 'project_full' or 'relative_images'.")

files = sorted([p for p in images_dir.glob("*") if p.is_file()])
if not files:
    raise SystemExit(f"Không tìm thấy ảnh trong: {images_dir}")

rows = []
for i, p in enumerate(files[:200], start=1):
    robot_id = random.choice(ROBOTS)
    # random ±1 ngày, ±180 phút
    dt = BASE_TIME + timedelta(days=random.randint(-1, 1),
                               minutes=random.randint(-180, 180))
    # tên file
    fname = p.name
    # ghép path theo style đã chọn
    img_path = f"{IMG_PREFIX}/{fname}"
    rows.append([i, robot_id, img_path, dt.strftime("%Y-%m-%d %H:%M:%S")])

out_path = imageDOWN_dir / CSV_OUT
with open(out_path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["img_id", "robot_id", "img_path", "timestamp"])
    w.writerows(rows)

print(f"✅ Wrote {len(rows)} rows to {out_path}")
print(f"   Example img_path: {rows[0][2]}")
