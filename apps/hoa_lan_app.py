import streamlit as st
import mysql.connector
import pandas as pd

# 🔹 Hàm kết nối MySQL
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",       # đổi nếu bạn dùng user khác
        password="",       # điền mật khẩu MySQL nếu có
        database="my_data"
    )

# 🔹 Lấy dữ liệu từ bảng hoa_lan
def load_data():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM hoa_lan")
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]
    cursor.close()
    conn.close()
    return pd.DataFrame(rows, columns=columns)

# 🔹 Giao diện Streamlit
st.set_page_config(page_title="Quản lý Hoa Lan", layout="wide")
st.title("🌸 Quản lý dữ liệu Hoa Lan")

# Load dữ liệu
df = load_data()

# Hiển thị toàn bộ dữ liệu
st.subheader("📋 Toàn bộ dữ liệu")
st.dataframe(df, use_container_width=True)

# Bộ lọc theo màu sắc
st.subheader("🎨 Lọc theo màu sắc")
mau_sac = st.selectbox("Chọn màu:", ["Tất cả"] + df["mausac"].unique().tolist())
if mau_sac != "Tất cả":
    st.dataframe(df[df["mausac"] == mau_sac], use_container_width=True)

# Bộ lọc theo giá
st.subheader("💰 Lọc theo giá")
gia_min, gia_max = st.slider(
    "Chọn khoảng giá:",
    float(df["gia"].min()), 
    float(df["gia"].max()), 
    (float(df["gia"].min()), float(df["gia"].max()))
)
st.dataframe(df[(df["gia"] >= gia_min) & (df["gia"] <= gia_max)], use_container_width=True)

# Tìm kiếm theo tên
st.subheader("🔍 Tìm kiếm theo tên")
search_name = st.text_input("Nhập tên hoa lan:")
if search_name:
    st.dataframe(df[df["ten"].str.contains(search_name, case=False, na=False)], use_container_width=True)
