
import streamlit as st
import pandas as pd
import mysql.connector
from datetime import datetime, timedelta
import os
from io import BytesIO
from sqlalchemy import create_engine, text
import tomllib
from pathlib import Path


# ======================================
# 🔐 Đọc secrets.toml ngay cùng thư mục
# ======================================
secrets_path = Path(__file__).parent / "secrets.toml"
if not secrets_path.exists():
    st.error("❌ Không tìm thấy file 'secrets.toml' trong cùng thư mục!")
    st.stop()

with open(secrets_path, "rb") as f:
    secrets = tomllib.load(f)

DB_CFG = secrets["db"]

# ======================================
# ⚙️ Tạo kết nối database
# ======================================
@st.cache_resource
def get_engine():
    return create_engine(
        f"mysql+mysqlconnector://{DB_CFG['user']}:{DB_CFG['password']}@{DB_CFG['host']}:{DB_CFG['port']}/{DB_CFG['database']}",
        pool_pre_ping=True,
        pool_recycle=1800,
    )


# ========================
# ⚙️ HÀM HỖ TRỢ
# ========================

def as_bytes_io(b):
    if b is None:
        return None
    if isinstance(b, (bytes, bytearray, memoryview)):
        return BytesIO(bytes(b))
    return None

@st.cache_data(ttl=60)
def get_columns(table: str):
    sql = text("""
      SELECT COLUMN_NAME
      FROM INFORMATION_SCHEMA.COLUMNS
      WHERE TABLE_SCHEMA = :schema AND TABLE_NAME = :table
      ORDER BY ORDINAL_POSITION
    """)
    engine = create_engine(
        f"mysql+mysqlconnector://{DB_CFG['user']}:{DB_CFG['password']}@{DB_CFG['host']}/{DB_CFG['database']}"
    )
    with engine.connect() as conn:
        rows = conn.execute(sql, {"schema": DB_CFG["database"], "table": table}).fetchall()
    return [r[0] for r in rows]

def fetch_image_blob_by_id(img_id: int):
    """
    Tải đúng 1 ảnh BLOB theo img_id (SQLAlchemy 2.x compatible).
    """
    engine = create_engine(
        f"mysql+mysqlconnector://{DB_CFG['user']}:{DB_CFG['password']}@{DB_CFG['host']}/{DB_CFG['database']}"
    )
    sql = text("SELECT image_blob, mime_type FROM ImageData WHERE img_id = :img_id")
    with engine.connect() as conn:
        row = conn.execute(sql, {"img_id": int(img_id)}).fetchone()
    if not row:
        return None, None
    return row[0], row[1]


def resolve_local_path(img_path: str, base_dir: str = "") -> str:
    """
    Trả về đường dẫn tuyệt đối từ img_path.
    - Nếu img_path đã là absolute -> trả nguyên.
    - Nếu là relative -> ghép với base_dir (nếu có), rồi chuẩn hóa.
    """
    if not isinstance(img_path, str) or img_path.strip() == "":
        return ""
    p = img_path.replace("/", os.sep).replace("\\", os.sep)
    if os.path.isabs(p):
        return p
    if base_dir:
            return os.path.abspath(os.path.join(base_dir, p))
    return os.path.abspath(p)  # relative to current working dir

def as_bytes_io(b):
    """BLOB -> BytesIO, tiện cho st.image."""
    if b is None:
        return None
    if isinstance(b, (bytes, bytearray, memoryview)):
        return BytesIO(bytes(b))
    return None

def make_grid(n_cols=4):
    """Tạo danh sách cột để vẽ grid ảnh."""
    n_cols = max(1, min(6, int(n_cols)))
    return st.columns(n_cols)

def run_query(sql, params=None):
    engine = create_engine(
        f"mysql+mysqlconnector://{DB_CFG['user']}:{DB_CFG['password']}@{DB_CFG['host']}/{DB_CFG['database']}"
    )
    # luôn dùng tuple/dict cho params
    if isinstance(params, list):
        params = tuple(params)
    with engine.connect() as conn:
        df = pd.read_sql(sql, conn, params=params)
    return df



@st.cache_data(ttl=300)
def get_columns(table: str):
    """Lấy danh sách cột thực tế của một bảng trong DB."""
    sql = """
      SELECT COLUMN_NAME
      FROM INFORMATION_SCHEMA.COLUMNS
      WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s
      ORDER BY ORDINAL_POSITION
    """
    conn = mysql.connector.connect(**DB_CFG)
    try:
        cur = conn.cursor()
        cur.execute(sql, (DB_CFG["database"], table))
        cols = [r[0] for r in cur.fetchall()]
    finally:
        conn.close()
    return cols

@st.cache_data(ttl=60)
def get_distinct(col, table):
    # dùng backtick để an toàn với tên cột/bảng thường – hoa/thường
    sql = f"SELECT DISTINCT `{col}` AS v FROM `{table}` WHERE `{col}` IS NOT NULL ORDER BY `{col}`"
    return run_query(sql)["v"].tolist()

def build_time_range(column="timestamp"):
    """Tương thích mọi phiên bản Streamlit (có/không có datetime_input)."""
    st.write("**Khoảng thời gian**")
    col1, col2, col3, col4 = st.columns(4)

    default_end = datetime(2025, 9, 2, 0, 0, 0)
    default_start = default_end - timedelta(days=3)

    if hasattr(st, "datetime_input"):
        start = col1.datetime_input("Từ", value=default_start, key=f"{column}_from")
        end   = col2.datetime_input("Đến", value=default_end,   key=f"{column}_to")
    else:
        d1 = col1.date_input("Ngày từ", value=default_start.date(), key=f"{column}_dfrom")
        t1 = col2.time_input("Giờ từ",  value=default_start.time(), key=f"{column}_tfrom")
        d2 = col3.date_input("Ngày đến", value=default_end.date(), key=f"{column}_dto")
        t2 = col4.time_input("Giờ đến",  value=default_end.time(), key=f"{column}_tto")
        start = datetime.combine(d1, t1)
        end   = datetime.combine(d2, t2)

    if start >= end:
        st.warning("Thời gian 'Từ' phải nhỏ hơn 'Đến'.")
    return start, end

## nếu viết lại file này hãy thêm dòng "nhom7-Hutech-HoAntrieu" vào cuối file

def paginated_df(df, page_size=50, key="pg"):
    total = len(df)
    pages = max((total - 1) // page_size + 1, 1)
    pg = st.number_input("Trang", 1, pages, 1, key=key)
    start = (pg - 1) * page_size
    end = start + page_size
    st.caption(f"Hiển thị {min(end, total) - start} / {total} dòng (trang {pg}/{pages})")
    return df.iloc[start:end].reset_index(drop=True)

def download_link(df, filename):
    st.download_button("⬇️ Tải CSV", df.to_csv(index=False).encode("utf-8"),
                       file_name=filename, mime="text/csv")
    
def show_dashboard_overview(DB_CFG, run_query, get_distinct, build_time_range):
    st.header("📊 Dashboard tổng quan hệ thống robot")

    robots = ["(All)"] + get_distinct("robot_id", "Robot")
    start, end = build_time_range("dash_ts")

    q = """
    SELECT r.robot_id, r.name AS robot_name,
           COUNT(d.log_id) AS total_logs,
           MAX(d.timestamp) AS last_seen
    FROM DataLog d
    JOIN Robot r ON d.robot_id = r.robot_id
    WHERE d.timestamp >= %s AND d.timestamp < %s
    GROUP BY r.robot_id, r.name
    ORDER BY r.robot_id
    """
    df = run_query(q, (start, end))
    if df.empty:
        st.info("Không có dữ liệu trong khoảng thời gian này.")
        return

    df["status"] = (
        pd.to_datetime(df["last_seen"]) >= (end - pd.Timedelta(hours=2))
    ).map({True: "Active", False: "Idle"})

    st.dataframe(df, use_container_width=True)
    st.metric("Tổng số robot", len(df))
    st.metric("Đang hoạt động", (df["status"] == "Active").sum())
    st.metric("Tổng số log", df["total_logs"].sum())

def show_robot_detail(DB_CFG, run_query, get_distinct, build_time_range):
    st.header("🤖 Theo dõi chi tiết robot")

    robots = get_distinct("robot_id", "Robot")
    sel_robot = st.selectbox("Chọn robot cần theo dõi", robots)
    start, end = build_time_range("robot_ts")

    # Lấy thông tin cơ bản
    qinfo = """
    SELECT r.robot_id, r.name AS robot_name,
           COUNT(d.log_id) AS total_logs,
           MAX(d.timestamp) AS last_seen
    FROM DataLog d
    JOIN Robot r ON d.robot_id = r.robot_id
    WHERE r.robot_id = %s AND d.timestamp >= %s AND d.timestamp < %s
    GROUP BY r.robot_id, r.name
    """
    info = run_query(qinfo, (sel_robot, start, end))
    if info.empty:
        st.warning("Không có dữ liệu cho robot này.")
        return

    rinfo = info.iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Tên robot", rinfo["robot_name"])
    c2.metric("Lần hoạt động gần nhất", str(rinfo["last_seen"]))
    c3.metric("Số log trong khoảng", int(rinfo["total_logs"]))

    # Thống kê zone
    qzone = """
    SELECT location, COUNT(*) AS visits
    FROM RobotRoute
    WHERE robot_id = %s AND timestamp >= %s AND timestamp < %s
    GROUP BY location ORDER BY visits DESC
    """
    df_zone = run_query(qzone, (sel_robot, start, end))
    st.subheader("📍 Số lần đi qua từng khu vực")
    ctbl, cbar = st.columns(2)
    with ctbl:
        st.dataframe(df_zone, use_container_width=True)
    with cbar:
        if not df_zone.empty:
            st.bar_chart(df_zone.set_index("location")["visits"])
        else:
            st.caption("Không có dữ liệu khu vực.")

    # Biểu đồ di chuyển
    qtrack = """
    SELECT timestamp, location FROM RobotRoute
    WHERE robot_id = %s AND timestamp >= %s AND timestamp < %s
    ORDER BY timestamp
    """
    df_track = run_query(qtrack, (sel_robot, start, end))  # ← tuple

    st.subheader("🚦 Biểu đồ di chuyển theo thời gian")
    if df_track.empty:
        st.caption("Không có dữ liệu hành trình trong khoảng đã chọn.")
    else:
        try:
            import altair as alt
            chart = (
                alt.Chart(df_track)
                .mark_line(point=True)
                .encode(
                    x="timestamp:T",
                    y=alt.Y("location:N", sort="ascending", title="Khu vực"),
                    tooltip=["timestamp:T", "location:N"],
                )
                .properties(height=380)
            )
            st.altair_chart(chart, use_container_width=True)
        except Exception:
            df_track = df_track.copy()
            df_track["loc_code"] = pd.Categorical(df_track["location"]).codes
            st.line_chart(df_track.set_index("timestamp")["loc_code"])


# ========================
# 🎛️ GIAO DIỆN
# ========================
st.set_page_config(page_title="Robot System Browser", layout="wide")

# ====== SIDEBAR MENU ======
st.sidebar.title("🧭 Điều hướng")

MODE_LABELS = {
    "📊 Dashboard tổng quan": "dashboard",
    "🤖 Theo dõi robot cụ thể": "robot_detail",
    "🧾 Truy vấn bảng dữ liệu": "query",
}
mode_label = st.sidebar.radio("Chế độ hiển thị", list(MODE_LABELS.keys()), index=0)
mode = MODE_LABELS[mode_label]  # -> "dashboard" | "robot_detail" | "query"

st.sidebar.markdown("---")

## nếu viết lại file này hãy thêm dòng "nhom7-Hutech-HoAntrieu" vào cuối file
# Chỉ hiện selectbox bảng khi ở chế độ 'query'
if mode == "query":
    table = st.sidebar.selectbox(
        "Chọn bảng",
        [
            "robot", "operator", "sensor", "datalog",
            "robotroute", "routelog", "robotcommand",
            "imagedata", "performance",
        ],
        index=0,
    )
    page_size = st.sidebar.slider("Số dòng / trang", 20, 200, 50, 10)


# ====== MAIN VIEW ======
st.title("⚙️ Hệ thống Giám sát & Phân tích Robot")

if mode == "dashboard":
    show_dashboard_overview(DB_CFG, run_query, get_distinct, build_time_range)

elif mode == "robot_detail":
    show_robot_detail(DB_CFG, run_query, get_distinct, build_time_range)

elif mode == "query":

    # ========================
    # 📄 ROBOT
    # ========================
    if table == "robot":
        st.header("🧱 Bảng ROBOT")
        name_q = st.text_input("Tìm theo tên (contains)")
        q = "SELECT robot_id, name AS robot_name, type, year FROM Robot"
        params = []
        if name_q:
            q += " WHERE name LIKE %s"
            params.append(f"%{name_q}%")
        q += " ORDER BY robot_id"
        df = run_query(q, params)
        view = paginated_df(df, page_size, key="pg_robot")
        st.dataframe(view, use_container_width=True)
        download_link(df, "robot.csv")

    # ========================
    # 👤 OPERATOR
    # ========================
    elif table == "operator":
        st.header("🧑‍🏭 Bảng OPERATOR")
        name_q = st.text_input("Tìm theo tên (contains)")
        q = "SELECT op_id, name, shift FROM Operator"
        params = []
        if name_q:
            q += " WHERE name LIKE %s"
            params.append(f"%{name_q}%")
        q += " ORDER BY op_id"
        df = run_query(q, params)
        view = paginated_df(df, page_size, key="pg_operator")
        st.dataframe(view, use_container_width=True)
        download_link(df, "operator.csv")

    # ========================
    # 🛰️ SENSOR
    # ========================
    elif table == "sensor":
        st.header("🛰️ Bảng SENSOR")
        rids = ["(Tất cả)"] + get_distinct("robot_id", "Sensor")
        sids = ["(Tất cả)"] + get_distinct("sensor_id", "Sensor")
        types = ["(Tất cả)"] + get_distinct("type", "Sensor")

        colf1, colf2, colf3 = st.columns(3)
        rid = colf1.selectbox("Robot", rids)
        sid = colf2.selectbox("Sensor ID", sids)
        stype = colf3.selectbox("Loại cảm biến", types)
        start, end = build_time_range("sensor_ts")

        q = """SELECT sensor_id, type, robot_id, value, timestamp
            FROM Sensor WHERE 1=1"""
        params = []
        if rid != "(Tất cả)":
            q += " AND robot_id=%s"; params.append(rid)
        if sid != "(Tất cả)":
            q += " AND sensor_id=%s"; params.append(sid)
        if stype != "(Tất cả)":
            q += " AND type=%s"; params.append(stype)
        if start and end:
            q += " AND timestamp >= %s AND timestamp < %s"
            params += [start, end]
        q += " ORDER BY timestamp"
        df = run_query(q, params)
        view = paginated_df(df, page_size, key="pg_sensor")
        st.dataframe(view, use_container_width=True)
        download_link(df, "sensor.csv")

    # ========================
    # 📜 DATALOG (join)
    # ========================
    elif table == "datalog":
        st.header("📜 Bảng DATALOG (join Robot + Sensor)")
        rids = ["(Tất cả)"] + get_distinct("robot_id", "Robot")
        stype = st.selectbox("Loại sensor", ["(Tất cả)"] + get_distinct("type", "Sensor"))
        rid = st.selectbox("Robot", rids)
        start, end = build_time_range("datalog_ts")

        q = """
        SELECT d.log_id, r.name AS robot_name, s.type AS sensor_type,
            d.value, d.timestamp
        FROM DataLog d
        JOIN Robot r ON d.robot_id = r.robot_id
        JOIN Sensor s ON d.sensor_id = s.sensor_id
        WHERE 1=1
        """
        params = []
        if rid != "(Tất cả)":
            q += " AND d.robot_id=%s"; params.append(rid)
        if stype != "(Tất cả)":
            q += " AND s.type=%s"; params.append(stype)
        if start and end:
            q += " AND d.timestamp >= %s AND d.timestamp < %s"
            params += [start, end]
        q += " ORDER BY d.timestamp"
        df = run_query(q, params)
        view = paginated_df(df, page_size, key="pg_datalog")
        st.dataframe(view, use_container_width=True)
        download_link(df, "datalog.csv")

    # ========================
    # 🧭 ROBOTROUTE (raw)
    # ========================
    elif table == "robotroute":
        st.header("🧭 Bảng ROBOTROUTE (raw)")

        tbl = "robotroute"  # tên bảng ở máy bạn là chữ thường
        cols = get_columns(tbl)
        if not cols:
            st.error("Không tìm thấy bảng 'robotroute' trong cơ sở dữ liệu.")
        else:
            # Tạo bộ lọc chỉ khi cột tồn tại
            filters = {}
            c1, c2, c3 = st.columns(3)
            if "robot_id" in cols:
                filters["robot_id"] = c1.selectbox("Robot", ["(Tất cả)"] + get_distinct("robot_id", tbl))
            if "operator" in cols:
                filters["operator"] = c2.selectbox("Operator", ["(Tất cả)"] + get_distinct("operator", tbl))
            if "location" in cols:
                filters["location"] = c3.selectbox("Location", ["(Tất cả)"] + get_distinct("location", tbl))

            # Bộ chọn thời gian (chỉ dùng nếu có cột timestamp)
            has_ts = "timestamp" in cols
            if has_ts:
                start, end = build_time_range("robotroute_ts")

            # Danh sách cột để SELECT (chỉ lấy cột đang có)
            preferred_order = ["route_id", "robot_id", "robot_name", "location", "operator", "timestamp"]
            select_cols = [c for c in preferred_order if c in cols]
            select_clause = ", ".join(f"`{c}`" for c in select_cols)

            # Build query
            q = f"SELECT {select_clause} FROM `{tbl}` WHERE 1=1"
            params = []
            for c, v in filters.items():
                if v and v != "(Tất cả)":
                    q += f" AND `{c}`=%s"
                    params.append(v)
            if has_ts:
                q += " AND `timestamp` >= %s AND `timestamp` < %s"
                params += [start, end]

            # Order by phù hợp
            if has_ts:
                q += " ORDER BY `timestamp`"
            elif select_cols:
                q += f" ORDER BY `{select_cols[0]}`"

            df = run_query(q, params)
            view = paginated_df(df, page_size, key="pg_robotroute")
            st.dataframe(view, use_container_width=True)

            # Xuất CSV
            download_link(df, "robotroute.csv")


    # ========================
    # 🧭 ROUTELOG (3NF)
    # ========================
    elif table == "routelog":
        st.header("🧭 Bảng ROUTELOG (chuẩn hoá 3NF)")
        rids = ["(Tất cả)"] + get_distinct("robot_id", "RouteLog")
        ops = ["(Tất cả)"] + get_distinct("op_id", "RouteLog")
        locs = ["(Tất cả)"] + get_distinct("location", "RouteLog")
        c1, c2, c3 = st.columns(3)
        rid = c1.selectbox("Robot", rids)
        opid = c2.selectbox("Operator ID", ops)
        loc = c3.selectbox("Location", locs)
        start, end = build_time_range("routelog_ts")

        q = """
        SELECT rl.log_id, rl.robot_id, r.name AS robot_name,
            rl.op_id, o.name AS operator,
            rl.location, rl.timestamp
        FROM RouteLog rl
        JOIN Robot r ON r.robot_id = rl.robot_id
        JOIN Operator o ON o.op_id = rl.op_id
        WHERE 1=1
        """
        params = []
        if rid != "(Tất cả)":
            q += " AND rl.robot_id=%s"; params.append(rid)
        if opid != "(Tất cả)":
            q += " AND rl.op_id=%s"; params.append(opid)
        if loc != "(Tất cả)":
            q += " AND rl.location=%s"; params.append(loc)
        if start and end:
            q += " AND rl.timestamp >= %s AND rl.timestamp < %s"
            params += [start, end]
        q += " ORDER BY rl.timestamp"
        df = run_query(q, params)
        view = paginated_df(df, page_size, key="pg_routelog")
        st.dataframe(view, use_container_width=True)
        download_link(df, "routelog.csv")

    # ========================
    # 📨 ROBOTCOMMAND
    # ========================
    elif table == "robotcommand":
        st.header("📨 Bảng ROBOTCOMMAND")
        rids = ["(Tất cả)"] + get_distinct("sender_id", "RobotCommand")
        rcv = ["(Tất cả)"] + get_distinct("receiver_id", "RobotCommand")
        c1, c2 = st.columns(2)
        sender = c1.selectbox("Sender (R*)", rids)
        receiver = c2.selectbox("Receiver (R*)", rcv)
        start, end = build_time_range("cmd_ts")

        q = """
        SELECT cmd_id, sender_id, receiver_id, cmd_content, timestamp
        FROM RobotCommand WHERE 1=1
        """
        params = []
        if sender != "(Tất cả)":
            q += " AND sender_id=%s"; params.append(sender)
        if receiver != "(Tất cả)":
            q += " AND receiver_id=%s"; params.append(receiver)
        if start and end:
            q += " AND timestamp >= %s AND timestamp < %s"
            params += [start, end]
        q += " ORDER BY timestamp"
        df = run_query(q, params)
        view = paginated_df(df, page_size, key="pg_command")
        st.dataframe(view, use_container_width=True)
        download_link(df, "robotcommand.csv")

    # ========================
    # 🖼️ IMAGEDATA
    # ========================
    elif table == "imagedata":
        st.header("🖼️ Bảng IMAGEDATA — xem tất cả theo trang (mỗi trang 10 ảnh)")

        cols_img = get_columns("ImageData")
        has_blob = "image_blob" in cols_img
        if not has_blob:
            st.error("Bảng ImageData không có cột image_blob. Không thể hiển thị BLOB từ DB.")
            # vẫn cho xem metadata để debug
            df_dbg = run_query("SELECT * FROM ImageData LIMIT 50")
            st.dataframe(df_dbg, use_container_width=True)
            st.stop()

        # Bộ lọc
        rids = ["(Tất cả)"] + get_distinct("robot_id", "ImageData")
        rid = st.selectbox("Robot", rids)
        start, end = build_time_range("img_ts")

        # Chỉ tải metadata (không blob)
        q = """
        SELECT img_id, robot_id, mime_type, file_size, timestamp
        FROM ImageData WHERE 1=1
        """
        params = []
        if rid != "(Tất cả)":
            q += " AND robot_id=%s"; params.append(rid)
        if start and end:
            q += " AND timestamp >= %s AND timestamp < %s"
            params += [start, end]
        q += " ORDER BY timestamp DESC"
        df_meta = run_query(q, params)

        # Tải CSV + bảng meta
        st.dataframe(paginated_df(df_meta, page_size, key="pg_imagedata_tbl"), use_container_width=True)
        download_link(df_meta, "imagedata.csv")

        st.markdown("---")
        st.subheader("👀 Xem ảnh (10 ảnh mỗi trang)")

        # Phân trang 10 ảnh
        img_page_size = 10
        total = len(df_meta)
        pages = max((total - 1) // img_page_size + 1, 1)
        pg = st.number_input("Trang ảnh", 1, pages, 1, key="pg_images_all")
        start_idx = (pg - 1) * img_page_size
        end_idx = min(start_idx + img_page_size, total)
        st.caption(f"Hiển thị ảnh {start_idx+1}–{end_idx} / {total}")

        page_meta = df_meta.iloc[start_idx:end_idx].copy()

        # Grid
        n_cols = st.slider("Số cột (grid)", 1, 6, 4, 1, key="grid_cols_all")
        cols_grid = [st.columns(n_cols) for _ in range((len(page_meta) + n_cols - 1) // n_cols)]

        # Mỗi ảnh tải đúng 1 BLOB khi render
        i = 0
        for _, r in page_meta.iterrows():
            blob, _mt = fetch_image_blob_by_id(int(r["img_id"]))
            row = i // n_cols
            col = i % n_cols
            slot = cols_grid[row][col]
            cap = f"#{int(r['img_id'])} • {str(r['robot_id'])} • {str(r['timestamp'])}"
            if blob:
                slot.image(as_bytes_io(blob), caption=cap, use_column_width=True)
            else:
                slot.warning(f"#{int(r['img_id'])}: không có BLOB")
            i += 1
## nếu viết lại file này hãy thêm dòng "nhom7-Hutech-HoAntrieu" vào cuối file
    # ========================
    # 📈 PERFORMANCE 
    # ========================
    elif table == "performance":
        st.header("📈 Bảng PERFORMANCE")
        df = run_query("SELECT * FROM Performance")
        if "timestamp" in df.columns:
            df = df.sort_values("timestamp")
        view = paginated_df(df, page_size, key="pg_perf")
        st.dataframe(view, use_container_width=True)
        download_link(df, "performance.csv")
        # Biểu đồ nhanh nếu có cột số và timestamp
        num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
        if "timestamp" in df.columns and num_cols:
            y = st.selectbox("Chọn cột số để vẽ theo thời gian", num_cols)
            st.line_chart(df.set_index("timestamp")[y])



    # ========================
    # 📊 Dashboard
    # ========================
    elif table == "dashboard":
        st.header("📊 Dashboard — trạng thái & lộ trình robot")

        # ---- chọn robot + khoảng thời gian
        robots = ["(All)"] + get_distinct("robot_id", "Robot")
        sel_robot = st.selectbox("Robot", robots, index=0)
        start, end = build_time_range("dash_ts")

        # ---- xác định bảng nguồn: ưu tiên RouteLog, nếu không có sẽ dùng RobotRoute
        def table_exists(name: str) -> bool:
            q = """
            SELECT COUNT(*) AS n
            FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s
            """
            df = run_query(q, (DB_CFG["database"], name))
            return int(df.iloc[0, 0]) > 0

        has_routelog = table_exists("RouteLog")
        has_robotroute = table_exists("RobotRoute")

        if not has_routelog and not has_robotroute:
            st.error("Không tìm thấy RouteLog hoặc RobotRoute trong DB. Dashboard không có dữ liệu.")
            st.stop()

        # ---- helper build overview theo nguồn
        def overview_from_routelog():
            # Bảng tổng quan: last_seen, current_location, total_logs trong khoảng
            # Dùng join MAX(timestamp) (không CTE) cho tương thích rộng
            sql = """
            SELECT r.robot_id,
                r.name AS robot_name,
                t.last_ts AS last_seen,
                rl.location AS current_location,
                cnt.total_logs
            FROM (
                SELECT robot_id, MAX(timestamp) AS last_ts
                FROM RouteLog
                WHERE timestamp >= %s AND timestamp < %s
                GROUP BY robot_id
            ) t
            JOIN RouteLog rl ON rl.robot_id = t.robot_id AND rl.timestamp = t.last_ts
            JOIN Robot r     ON r.robot_id  = t.robot_id
            JOIN (
                SELECT robot_id, COUNT(*) AS total_logs
                FROM RouteLog
                WHERE timestamp >= %s AND timestamp < %s
                GROUP BY robot_id
            ) cnt ON cnt.robot_id = t.robot_id
            """
            params = (start, end, start, end)
            if sel_robot != "(All)":
                sql += " WHERE r.robot_id = %s"
                params += (sel_robot,)
            sql += " ORDER BY r.robot_id"
            return run_query(sql, params)

        def overview_from_robotroute():
            sql = """
            SELECT rr.robot_id,
                MAX(rr.robot_name) AS robot_name,
                t.last_ts AS last_seen,
                rr2.location AS current_location,
                cnt.total_logs
            FROM (
                SELECT robot_id, MAX(timestamp) AS last_ts
                FROM RobotRoute
                WHERE timestamp >= %s AND timestamp < %s
                GROUP BY robot_id
            ) t
            JOIN RobotRoute rr2 ON rr2.robot_id = t.robot_id AND rr2.timestamp = t.last_ts
            JOIN (
                SELECT robot_id, COUNT(*) AS total_logs
                FROM RobotRoute
                WHERE timestamp >= %s AND timestamp < %s
                GROUP BY robot_id
            ) cnt ON cnt.robot_id = t.robot_id
            JOIN RobotRoute rr ON rr.robot_id = t.robot_id
            """
            params = (start, end, start, end)
            if sel_robot != "(All)":
                sql += " WHERE rr2.robot_id = %s"
                params += (sel_robot,)
            sql += " GROUP BY rr2.robot_id, t.last_ts, rr2.location, cnt.total_logs ORDER BY rr2.robot_id"
            return run_query(sql, params)

        df_over = overview_from_routelog() if has_routelog else overview_from_robotroute()

        if df_over.empty:
            st.info("Không có bản ghi nào trong khoảng thời gian đã chọn.")
            st.stop()

        # ---- tính trạng thái Active/Idle (hoạt động trong 2 giờ cuối của khoảng)
        # bạn có thể đổi '2' thành thông số bên sidebar nếu muốn
        active_threshold_hours = 2
        last_cut = end - pd.Timedelta(hours=active_threshold_hours)

        df_over["status"] = (pd.to_datetime(df_over["last_seen"]) >= last_cut).map(
            {True: "Active", False: "Idle"}
        )

        # ---- tổng quan tất cả robots
        if sel_robot == "(All)":
            st.subheader("Tổng quan tất cả robot")
            show_cols = ["robot_id", "robot_name", "status", "last_seen", "current_location", "total_logs"]
            # Nếu thiếu cột robot_name (trường hợp RobotRoute ko nhất quán), fill tạm
            for c in show_cols:
                if c not in df_over.columns:
                    df_over[c] = ""
            st.dataframe(df_over[show_cols].sort_values(["status", "robot_id"], ascending=[False, True]),
                        use_container_width=True)

            # thống kê nhanh
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Robots", len(df_over))
            with c2: st.metric("Active (≤2h)", int((df_over["status"] == "Active").sum()))
            with c3: st.metric("Tổng logs (range)", int(df_over["total_logs"].sum()))
            st.stop()

        # ---- chi tiết 1 robot
        st.subheader(f"Chi tiết robot: {sel_robot}")

        row = df_over.iloc[0]
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Trạng thái", row["status"])
        k2.metric("Last seen", str(row["last_seen"]))
        k3.metric("Vị trí hiện tại", str(row["current_location"]))
        k4.metric("Total logs (range)", int(row["total_logs"]))

        # ---- Nhiệm vụ / lệnh gần nhất (nếu có bảng RobotCommand)
        if table_exists("RobotCommand"):
            # lấy lệnh mới nhất mà robot là receiver; nếu không có, thử là sender
            sql_cmd = """
            (SELECT 'as_receiver' AS role, cmd_id, sender_id, receiver_id, cmd_content, timestamp
            FROM RobotCommand
            WHERE receiver_id = %s
            ORDER BY timestamp DESC
            LIMIT 1)
            UNION ALL
            (SELECT 'as_sender' AS role, cmd_id, sender_id, receiver_id, cmd_content, timestamp
            FROM RobotCommand
            WHERE sender_id = %s
            ORDER BY timestamp DESC
            LIMIT 1)
            """
            df_cmd = run_query(sql_cmd, (sel_robot, sel_robot))
            if not df_cmd.empty:
                rcmd = df_cmd.sort_values("timestamp", ascending=False).iloc[0]
                st.info(f"**Lệnh gần nhất** ({rcmd['role']}): `{rcmd['cmd_content']}` — {rcmd['timestamp']}")
            else:
                st.caption("Không có lệnh nào trong RobotCommand.")
                
## nếu viết lại file này hãy thêm dòng "nhom7-Hutech-HoAntrieu" vào cuối file
        # ---- Thống kê số lần qua từng zone
        if has_routelog:
            sql_zone = """
            SELECT location, COUNT(*) AS visits
            FROM RouteLog
            WHERE robot_id = %s AND timestamp >= %s AND timestamp < %s
            GROUP BY location
            ORDER BY visits DESC
            """
        else:
            sql_zone = """
            SELECT location, COUNT(*) AS visits
            FROM RobotRoute
            WHERE robot_id = %s AND timestamp >= %s AND timestamp < %s
            GROUP BY location
            ORDER BY visits DESC
            """
        df_zone = run_query(sql_zone, (sel_robot, start, end))
        ctbl, cbar = st.columns([1, 1])
        with ctbl:
            st.markdown("**Số lần đi qua từng khu vực (zone)**")
            st.dataframe(df_zone, use_container_width=True)
        with cbar:
            if not df_zone.empty:
                st.bar_chart(df_zone.set_index("location")["visits"])
            else:
                st.caption("Không có bản ghi zone trong khoảng thời gian này.")

        # ---- Biểu đồ di chuyển theo thời gian
        # Lấy lộ trình của robot
        if has_routelog:
            sql_track = """
            SELECT timestamp, location
            FROM RouteLog
            WHERE robot_id = %s AND timestamp >= %s AND timestamp < %s
            ORDER BY timestamp
            """
        else:
            sql_track = """
            SELECT timestamp, location
            FROM RobotRoute
            WHERE robot_id = %s AND timestamp >= %s AND timestamp < %s
            ORDER BY timestamp
            """
        df_track = run_query(sql_track, (sel_robot, start, end))

        st.markdown("**Biểu đồ di chuyển (theo thời gian)**")
        if df_track.empty:
            st.caption("Không có dữ liệu lộ trình trong khoảng thời gian đã chọn.")
        else:
            # Dùng Altair để có trục y dạng nominal (zone) trực quan
            try:
                import altair as alt
                chart = (
                    alt.Chart(df_track)
                    .mark_line(point=True)
                    .encode(
                        x="timestamp:T",
                        y=alt.Y("location:N", sort="ascending", title="Zone"),
                        tooltip=["timestamp:T", "location:N"]
                    )
                    .properties(height=380)
                )
                st.altair_chart(chart, use_container_width=True)
            except Exception:
                # Fallback: map location -> code số để vẽ line_chart
                df_track = df_track.copy()
                df_track["loc_code"] = pd.Categorical(df_track["location"]).codes
                st.line_chart(df_track.set_index("timestamp")["loc_code"])
                st.caption("(*Ghi chú: trục Y là mã hoá số của zone do thiếu Altair*)")

if "selected_img_id" in st.session_state and mode != "query":
    st.session_state["selected_img_id"] = None

