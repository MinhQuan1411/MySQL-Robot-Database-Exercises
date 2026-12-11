import csv
import random
from datetime import datetime, timedelta

# ===== CONFIG =====
OUTPUT_FILE = "RobotRoute.csv"
NUM_ROWS = 1000

robots = [
    ("R1", "AlphaBot"),
    ("R2", "BetaBot"),
    ("R3", "GammaBot"),
]

locations = ["Zone_A", "Zone_B", "Zone_C", "Zone_D", "Zone_E", "Dock", "Charging", "Inspection"]
operators = ["Minh Quan", "Vu Thanh", "An Trieu"]

# 70% dữ liệu trong ngày 2025-09-01, 30% rải quanh ±2 ngày
base_day = datetime(2025, 9, 1, 0, 0, 0)

def random_timestamp():
    # chọn ngày
    day_offset = 0 if random.random() < 0.7 else random.randint(-2, 2)
    # chọn phút trong ngày (0..1439) + giây = 0 để ổn định
    minute_of_day = random.randint(0, 24*60 - 1)
    dt = base_day + timedelta(days=day_offset, minutes=minute_of_day)
    return dt

rows = []
seen = set()  # để đảm bảo không trùng (robot_id, timestamp)

while len(rows) < NUM_ROWS:
    robot_id, robot_name = random.choice(robots)
    location = random.choice(locations)
    operator = random.choice(operators)

    dt = random_timestamp()

    # CHỐT ĐỊNH DẠNG CHUẨN MySQL
    ts_str = dt.strftime("%Y-%m-%d %H:%M:%S")

    # ràng buộc khóa: không cho trùng (robot_id, timestamp)
    key = (robot_id, ts_str)
    if key in seen:
        continue
    seen.add(key)

    rows.append([robot_id, robot_name, location, operator, ts_str])

# GHI CSV (không BOM, chỉ ASCII/UTF-8)
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["robot_id", "robot_name", "location", "operator", "timestamp"])
    w.writerows(rows)

print(f"OK: wrote {len(rows)} rows to {OUTPUT_FILE}")
