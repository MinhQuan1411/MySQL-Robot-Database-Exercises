# run in terminal: pip install streamlit pandas mysql-connector-python

import streamlit as st
import pandas as pd
import mysql.connector
from mysql.connector import Error

st.set_page_config(page_title="ORCHID SQL Explorer", page_icon="🌸", layout="wide")

# ---------------- Config & Connection ----------------
DEFAULT_CFG = {"host": "127.0.0.1", "user": "root", "password": "YOUR_MYSQL_PASSWORD", "database": "ORCHID"}

def load_cfg():
    try:
        if "mysql" in st.secrets:
            return dict(st.secrets["mysql"]), "secrets.toml"
    except Exception:
        pass
    return DEFAULT_CFG, "defaults in code"

@st.cache_resource(show_spinner=False)
def get_conn(cfg: dict):
    return mysql.connector.connect(
        host=cfg["host"],
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
        charset="utf8mb4",
        collation="utf8mb4_unicode_ci",
    )

def sql_df(conn, query, params=()):
    cur = conn.cursor()
    cur.execute(query, params)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description]
    cur.close()
    return pd.DataFrame(rows, columns=cols)

cfg, src = load_cfg()
try:
    conn = get_conn(cfg)
    st.sidebar.success(f"✅ Connected {cfg['database']} @ {cfg['host']} ({src})")
except Error as e:
    st.sidebar.error(f"❌ MySQL connection error: {e}")
    st.stop()

st.title("🌸 ORCHID SQL Explorer")

# ---------------- Helper: CSV downloader ----------------
def show_table(df: pd.DataFrame, name: str):
    st.dataframe(df, use_container_width=True, hide_index=True)
    if not df.empty:
        st.download_button(
            f"⬇️ Tải CSV: {name}",
            data=df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"{name}.csv",
            mime="text/csv",
        )

# ---------------- Tabs ----------------
tab_basic, tab_adv = st.tabs(["1) Truy vấn cơ bản", "2) Truy vấn nâng cao"])

# ====== Basic Queries ======
with tab_basic:
    st.subheader("1. Lấy 10 dòng đầu tiên")
    if st.button("Chạy truy vấn #1"):
        df = sql_df(conn, "SELECT * FROM orchid ORDER BY ID LIMIT 10;")
        show_table(df, "top10")

    st.divider()

    st.subheader("2. Tìm tất cả 'Lan Hồ Điệp' có giá bán > ngưỡng")
    price_thresh = st.number_input("Ngưỡng giá (VND)", min_value=0, value=1_000_000, step=100_000)
    if st.button("Chạy truy vấn #2"):
        df = sql_df(
            conn,
            """
            SELECT *
            FROM orchid
            WHERE Loai LIKE %s AND GiaBan_VND > %s
            ORDER BY GiaBan_VND DESC;
            """,
            ("%Lan Hồ Điệp%", int(price_thresh)),
        )
        show_table(df, "lan_ho_diep_gia_lon_hon_nguong")

    st.divider()

    st.subheader("3. Đếm số lượng mẫu theo từng Loai")
    if st.button("Chạy truy vấn #3"):
        df = sql_df(
            conn,
            """
            SELECT Loai, COUNT(*) AS SoLuong
            FROM orchid
            GROUP BY Loai
            ORDER BY SoLuong DESC, Loai;
            """,
        )
        show_table(df, "dem_so_luong_theo_loai")

    st.divider()

    st.subheader("4. Tính giá trung bình theo từng NguonGoc")
    if st.button("Chạy truy vấn #4"):
        df = sql_df(
            conn,
            """
            SELECT NguonGoc, ROUND(AVG(GiaBan_VND), 0) AS GiaTrungBinh
            FROM orchid
            GROUP BY NguonGoc
            ORDER BY GiaTrungBinh DESC, NguonGoc;
            """,
        )
        show_table(df, "gia_trung_binh_theo_nguon_goc")

# ====== Advanced Queries ======
with tab_adv:
    st.subheader("1. Loại lan có đường kính hoa trung bình lớn nhất")
    if st.button("Chạy nâng cao #1"):
        df = sql_df(
            conn,
            """
            SELECT Loai, ROUND(AVG(DuongKinhHoa_cm), 2) AS DuongKinhTB
            FROM orchid
            GROUP BY Loai
            ORDER BY DuongKinhTB DESC
            LIMIT 1;
            """,
        )
        show_table(df, "loai_duong_kinh_tb_lon_nhat")

    st.divider()

    st.subheader("2. Danh sách mẫu có DoHiem = 'Rất hiếm' và HuongThom = 'Đậm'")
    if st.button("Chạy nâng cao #2"):
        df = sql_df(
            conn,
            """
            SELECT *
            FROM orchid
            WHERE DoHiem = 'Rất hiếm' AND HuongThom = 'Đậm'
            ORDER BY GiaBan_VND DESC, ID;
            """,
        )
        show_table(df, "rat_hiem_va_huong_dam")

    st.divider()

    st.subheader("3. Top N mẫu đắt nhất")
    top_n = st.number_input("Chọn N", min_value=1, max_value=100, value=5, step=1)
    if st.button("Chạy nâng cao #3"):
        df = sql_df(
            conn,
            f"""
            SELECT *
            FROM orchid
            ORDER BY GiaBan_VND DESC, ID
            LIMIT {int(top_n)};
            """,
        )
        show_table(df, f"top_{int(top_n)}_dat_nhat")

    st.divider()

    st.subheader("4. Trung bình AnhSang_Lux và DoAmThichHop_% theo từng Loai")
    if st.button("Chạy nâng cao #4"):
        df = sql_df(
            conn,
            """
            SELECT Loai,
                   ROUND(AVG(AnhSang_Lux), 2)      AS AnhSangLux_TB,
                   ROUND(AVG(`DoAmThichHop_%`), 2) AS DoAmThichHop_TB
            FROM orchid
            GROUP BY Loai
            ORDER BY Loai;
            """,
        )
        show_table(df, "tb_anh_sang_va_do_am_theo_loai")

st.caption("💡 Thay thông số ở sidebar bằng `.streamlit/secrets.toml` nếu muốn ẩn mật khẩu. Dữ liệu Unicode hỗ trợ nhờ utf8mb4.")
