import streamlit as st
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from PIL import Image
import base64

# ==========================
# 🌄 BACKGROUND IMAGE (HÌNH NỀN Y TẾ)
# ==========================
def add_bg_from_local(image_file):
    with open(image_file, "rb") as img:
        b64 = base64.b64encode(img.read()).decode()
    css = f"""
    <style>
    [data-testid="stAppViewContainer"] > .main {{
        background-image: url("data:image/png;base64,{b64}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    [data-testid="stHeader"] {{
        background: rgba(0, 0, 0, 0);
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

add_bg_from_local("hospital_bg.jpg")  # thêm ảnh background (ví dụ ảnh bệnh viện, y tế)

# ==========================
# 🔧 KẾT NỐI DATABASE
# ==========================
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_MYSQL_PASSWORD",  # đổi theo MySQL của bạn
        database="hospital_robot_system"
    )

# ==========================
# 🧍 THÊM BỆNH NHÂN
# ==========================
def add_patient(full_name, address, birth_year, room_number):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO Patients (full_name, address, birth_year, room_number)
        VALUES (%s, %s, %s, %s)
    """, (full_name, address, birth_year, room_number))
    conn.commit()
    conn.close()

# ==========================
# 💊 THÊM ĐƠN THUỐC
# ==========================
def add_prescription(patient_id, prescriber, selected_items):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO Prescriptions (patient_id, prescriber, total_items, notes)
        VALUES (%s, %s, %s, %s)
    """, (patient_id, prescriber, len(selected_items), "Đơn thuốc tự động từ giao diện"))
    prescription_id = cur.lastrowid

    for item in selected_items:
        cur.execute("""
            INSERT INTO PrescriptionItems (prescription_id, medicine_id, quantity, dose)
            VALUES (%s, %s, %s, %s)
        """, (prescription_id, item["id"], item["qty"], item["dose"]))

    conn.commit()
    conn.close()
    return prescription_id

# ==========================
# 🚀 GIAO THUỐC VÀ HOÀN THÀNH
# ==========================
def assign_robot(prescription_id, robot_id, doctor_name):
    conn = get_connection()
    cur = conn.cursor()
    cur.callproc("assignTransport", (prescription_id, robot_id, doctor_name))
    conn.commit()
    conn.close()

def complete_delivery(prescription_id, robot_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.callproc("completeTransport", (prescription_id, robot_id))
    conn.commit()
    conn.close()

# ==========================
# 📜 LỊCH SỬ GIAO THUỐC (CÓ LỌC NGÀY + PHÂN TRANG)
# ==========================
def get_delivery_history(start_date=None, end_date=None, page=1, per_page=20):
    conn = get_connection()
    query = "SELECT * FROM v_transport_history WHERE 1=1"
    params = []

    if start_date:
        query += " AND DATE(start_time) >= %s"
        params.append(start_date)
    if end_date:
        query += " AND DATE(end_time) <= %s"
        params.append(end_date)

    query += " ORDER BY start_time DESC LIMIT %s OFFSET %s"
    params.extend([per_page, (page - 1) * per_page])

    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_total_records(start_date=None, end_date=None):
    conn = get_connection()
    query = "SELECT COUNT(*) AS total FROM v_transport_history WHERE 1=1"
    params = []
    if start_date:
        query += " AND DATE(start_time) >= %s"
        params.append(start_date)
    if end_date:
        query += " AND DATE(end_time) <= %s"
        params.append(end_date)
    cur = conn.cursor(dictionary=True)
    cur.execute(query, params)
    total = cur.fetchone()["total"]
    conn.close()
    return total

# ==========================
# 📊 BIỂU ĐỒ HOẠT ĐỘNG ROBOT
# ==========================
def get_robot_activity_chart():
    conn = get_connection()
    query = """
        SELECT r.name AS robot_name, COUNT(t.transport_id) AS deliveries
        FROM TransportLogs t
        JOIN Robots r ON t.robot_id = r.robot_id
        WHERE t.status='completed'
        GROUP BY r.robot_id
        ORDER BY deliveries DESC;
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# ==========================
# 🌈 GIAO DIỆN STREAMLIT
# ==========================
st.set_page_config(page_title="Hệ thống Robot Y tế", layout="wide")

st.markdown("<h1 style='text-align:center;color:#003366;'>🤖 HỆ THỐNG ROBOT Y TẾ VẬN CHUYỂN THUỐC</h1>", unsafe_allow_html=True)

menu = st.sidebar.radio("📋 Chức năng:", [
    "1️⃣ Thêm bệnh nhân",
    "2️⃣ Ghi toa thuốc",
    "3️⃣ Giao thuốc bằng robot",
    "4️⃣ Hoàn thành giao hàng",
    "5️⃣ Lịch sử giao thuốc",
    "6️⃣ Biểu đồ hoạt động robot"
])

# -------------------------------
# 🧍 THÊM BỆNH NHÂN
# -------------------------------
if menu == "1️⃣ Thêm bệnh nhân":
    st.header("🧍 Nhập thông tin bệnh nhân")
    name = st.text_input("Họ và tên")
    address = st.text_input("Địa chỉ")
    birth_year = st.number_input("Năm sinh", 1900, 2025, 2000)
    room = st.text_input("Phòng bệnh")

    if st.button("💾 Lưu bệnh nhân"):
        if name:
            add_patient(name, address, birth_year, room)
            st.success(f"✅ Đã thêm bệnh nhân: {name}")
        else:
            st.warning("⚠️ Vui lòng nhập tên bệnh nhân!")

# -------------------------------
# 📦 LỊCH SỬ GIAO THUỐC (LỌC + PHÂN TRANG)
# -------------------------------
elif menu == "5️⃣ Lịch sử giao thuốc":
    st.header("📜 Lịch sử giao thuốc của robot")

    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("📅 Từ ngày", value=None)
    with col2:
        end_date = st.date_input("📅 Đến ngày", value=None)

    total_records = get_total_records(start_date, end_date)
    per_page = 20
    total_pages = max(1, (total_records + per_page - 1) // per_page)

    page = st.number_input("Trang", min_value=1, max_value=total_pages, step=1)

    df = get_delivery_history(start_date, end_date, page)
    if not df.empty:
        st.dataframe(df, use_container_width=True)
        st.caption(f"📄 Trang {page}/{total_pages} | Tổng số bản ghi: {total_records}")
    else:
        st.info("❗ Không có dữ liệu trong khoảng thời gian này.")

# -------------------------------
# 📊 BIỂU ĐỒ HOẠT ĐỘNG ROBOT
# -------------------------------
elif menu == "6️⃣ Biểu đồ hoạt động robot":
    st.header("📊 So sánh tần suất hoạt động giữa các robot")

    df = get_robot_activity_chart()
    if not df.empty:
        fig, ax = plt.subplots(figsize=(7, 4))
        bars = ax.barh(df["robot_name"], df["deliveries"], color=plt.cm.Blues(range(len(df))))
        ax.bar_label(bars, labels=[f"{val}" for val in df["deliveries"]], padding=5)
        ax.set_xlabel("Số đơn thuốc đã giao")
        ax.set_ylabel("Tên robot")
        ax.set_title("Robot hoạt động nhiều nhất", fontsize=14, color="#003366")
        st.pyplot(fig)
    else:
        st.info("📊 Chưa có dữ liệu vận chuyển để hiển thị biểu đồ.")
