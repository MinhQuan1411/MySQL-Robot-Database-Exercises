import streamlit as st
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date

# ==========================
# 🔧 KẾT NỐI DATABASE
# ==========================
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_MYSQL_PASSWORD",  # đổi lại theo MySQL của bạn
        database="hospital_robot_system"
    )

# ==========================
# 🧍 THÊM BỆNH NHÂN
# ==========================
def add_patient(full_name, address, birth_date, room_number):
    birth_year = birth_date.year if birth_date else None
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO Patients (full_name, address, birth_year, room_number)
        VALUES (%s, %s, %s, %s)
    """, (full_name, address, birth_year, room_number))
    conn.commit()
    cur.close()
    conn.close()

# ==========================
# 💊 GHI TOA THUỐC
# ==========================
def add_prescription(patient_id, prescriber, selected_items):
    if selected_items:
        note = "; ".join(
            [f"{it['name']} x{it['qty']} ({it['dose']})" for it in selected_items]
        )
    else:
        note = ""

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO Prescriptions (patient_id, prescriber, total_items, notes)
        VALUES (%s, %s, %s, %s)
    """, (patient_id, prescriber, len(selected_items), note))
    prescription_id = cur.lastrowid

    for item in selected_items:
        cur.execute("""
            INSERT INTO PrescriptionItems (prescription_id, medicine_id, quantity, dose)
            VALUES (%s, %s, %s, %s)
        """, (prescription_id, item["id"], item["qty"], item["dose"]))

    conn.commit()
    cur.close()
    conn.close()
    return prescription_id

# ==========================
# 🚚 QUẢN LÝ GIAO THUỐC
# ==========================
def assign_robot(prescription_id, robot_id, assigned_by):
    conn = get_connection()
    cur = conn.cursor()
    cur.callproc("assignTransport", (prescription_id, robot_id, assigned_by))
    conn.commit()
    cur.close()
    conn.close()

def complete_delivery(prescription_id, robot_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.callproc("completeTransport", (prescription_id, robot_id))
    conn.commit()
    cur.close()
    conn.close()

# ==========================
# 🧩 CRUD cho TransportLogs
# ==========================
def add_transport(prescription_id, robot_id, assigned_by):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO TransportLogs (prescription_id, robot_id, status, started_at, assigned_by)
        VALUES (%s, %s, 'assigned', NOW(), %s)
    """, (prescription_id, robot_id, assigned_by))
    conn.commit()
    cur.close()
    conn.close()

def update_transport(transport_id, status):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE TransportLogs
        SET status=%s, finished_at=CASE WHEN %s='completed' THEN NOW() ELSE finished_at END
        WHERE transport_id=%s
    """, (status, status, transport_id))
    conn.commit()
    cur.close()
    conn.close()

def delete_transport(transport_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM TransportLogs WHERE transport_id=%s", (transport_id,))
    conn.commit()
    cur.close()
    conn.close()

# ==========================
# 📊 THỐNG KÊ & LỊCH SỬ
# ==========================
def get_delivery_history(start_date=None, end_date=None):
    conn = get_connection()
    query = """
        SELECT 
            t.transport_id,
            r.name AS robot_name,
            p2.full_name AS patient_name,
            pr.prescriber AS doctor_name,
            pr.notes AS prescription_note,
            t.status,
            t.started_at,
            t.finished_at,
            t.assigned_by
        FROM TransportLogs t
        JOIN Robots r ON t.robot_id = r.robot_id
        JOIN Prescriptions pr ON t.prescription_id = pr.prescription_id
        JOIN Patients p2 ON pr.patient_id = p2.patient_id
        WHERE 1=1
    """
    params = []
    if start_date:
        query += " AND DATE(t.started_at) >= %s"
        params.append(start_date.strftime("%Y-%m-%d"))
    if end_date:
        query += " AND DATE(t.finished_at) <= %s"
        params.append(end_date.strftime("%Y-%m-%d"))

    query += " ORDER BY t.started_at DESC"
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_robot_activity_chart(start_date=None, end_date=None):
    conn = get_connection()
    query = """
        SELECT r.name AS robot_name, COUNT(t.transport_id) AS deliveries
        FROM TransportLogs t
        JOIN Robots r ON t.robot_id = r.robot_id
        WHERE t.status='completed'
    """
    params = []
    if start_date:
        query += " AND DATE(t.started_at) >= %s"
        params.append(start_date.strftime("%Y-%m-%d"))
    if end_date:
        query += " AND DATE(t.finished_at) <= %s"
        params.append(end_date.strftime("%Y-%m-%d"))
    query += " GROUP BY r.robot_id ORDER BY deliveries DESC"
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

# ==========================
# 🌈 GIAO DIỆN STREAMLIT
# ==========================
st.set_page_config(page_title="Hệ thống Robot Y tế", layout="wide")
st.title("🤖 HỆ THỐNG ROBOT Y TẾ VẬN CHUYỂN THUỐC")

menu = st.sidebar.radio("📋 Chức năng:", [
    "1️⃣ Thêm bệnh nhân",
    "2️⃣ Ghi toa thuốc",
    "3️⃣ Giao thuốc bằng robot",
    "4️⃣ Hoàn thành giao hàng",
    "5️⃣ Quản lý vận chuyển (CRUD)",
    "6️⃣ Lịch sử giao thuốc",
    "7️⃣ Biểu đồ hoạt động robot"
])

# -------------------------------
# 1️⃣ Thêm bệnh nhân
# -------------------------------
if menu == "1️⃣ Thêm bệnh nhân":
    st.header("🧍 Nhập thông tin bệnh nhân")
    name = st.text_input("Họ và tên")
    address = st.text_input("Địa chỉ")
    birth_date = st.date_input("Ngày sinh", value=date(2000, 1, 1))
    room = st.text_input("Phòng bệnh")

    if st.button("💾 Lưu bệnh nhân"):
        if name:
            add_patient(name, address, birth_date, room)
            st.success(f"✅ Đã thêm bệnh nhân: {name}")
        else:
            st.warning("⚠️ Vui lòng nhập tên bệnh nhân!")

# -------------------------------
# 2️⃣ Ghi toa thuốc
# -------------------------------
elif menu == "2️⃣ Ghi toa thuốc":
    st.header("💊 Ghi toa thuốc cho bệnh nhân")
    conn = get_connection()
    patients = pd.read_sql("SELECT patient_id, full_name FROM Patients", conn)
    medicines = pd.read_sql("SELECT medicine_id, name, description FROM Medicines", conn)
    conn.close()

    if not patients.empty:
        patient = st.selectbox("Chọn bệnh nhân", patients["full_name"])
        patient_id = int(patients.loc[patients["full_name"] == patient, "patient_id"].values[0])
        doctor = st.text_input("Tên bác sĩ kê toa")

        st.subheader("Chọn thuốc và nhập liều lượng")
        selected_items = []
        for _, row in medicines.iterrows():
            key = f"chk_{row['medicine_id']}"
            if st.checkbox(f"{row['name']} — {row['description']}", key=key):
                qty = st.number_input(f"Số lượng {row['name']}", 1, 100, 1, key=f"qty_{row['medicine_id']}")
                dose = st.text_input(f"Liều dùng cho {row['name']}", "1 viên/lần x2/ngày", key=f"dose_{row['medicine_id']}")
                selected_items.append({"id": row["medicine_id"], "name": row["name"], "qty": qty, "dose": dose})

        if st.button("💊 Ghi đơn thuốc"):
            if selected_items and doctor:
                pres_id = add_prescription(patient_id, doctor, selected_items)
                st.success(f"✅ Đã ghi đơn #{pres_id} cho bệnh nhân {patient}")
            else:
                st.warning("⚠️ Chưa chọn thuốc hoặc chưa nhập tên bác sĩ!")

# -------------------------------
# 3️⃣ Giao thuốc bằng robot
# -------------------------------
elif menu == "3️⃣ Giao thuốc bằng robot":
    st.header("🚚 Giao thuốc đến bệnh nhân")
    conn = get_connection()
    pres = pd.read_sql("SELECT prescription_id, prescriber FROM Prescriptions WHERE status='pending'", conn)
    robots = pd.read_sql("SELECT robot_id, name FROM Robots WHERE status='idle'", conn)
    conn.close()

    if not pres.empty and not robots.empty:
        p_id = st.selectbox("Chọn đơn thuốc", pres["prescription_id"])
        r_name = st.selectbox("Chọn robot", robots["name"])
        robot_id = int(robots.loc[robots["name"] == r_name, "robot_id"].values[0])
        assigned_by = pres.loc[pres["prescription_id"] == p_id, "prescriber"].values[0]

        if st.button("🚀 Giao đơn thuốc"):
            assign_robot(int(p_id), int(robot_id), assigned_by)
            st.success(f"✅ Đã giao đơn #{p_id} cho robot {r_name}")
    else:
        st.info("⚠️ Không có đơn thuốc đang chờ hoặc robot rảnh.")

# -------------------------------
# 4️⃣ Hoàn thành giao hàng
# -------------------------------
elif menu == "4️⃣ Hoàn thành giao hàng":
    st.header("✅ Hoàn thành giao đơn thuốc")
    conn = get_connection()
    delivering = pd.read_sql("""
        SELECT p.prescription_id, r.name AS robot_name, r.robot_id
        FROM Prescriptions p
        JOIN TransportLogs t ON p.prescription_id = t.prescription_id
        JOIN Robots r ON t.robot_id = r.robot_id
        WHERE p.status='delivering' AND t.status='in_progress'
    """, conn)
    conn.close()

    if not delivering.empty:
        p_id = st.selectbox("Chọn đơn thuốc đang giao", delivering["prescription_id"])
        robot_id = int(delivering.loc[delivering["prescription_id"] == p_id, "robot_id"].values[0])
        robot_name = delivering.loc[delivering["prescription_id"] == p_id, "robot_name"].values[0]

        if st.button("🏁 Xác nhận hoàn thành"):
            complete_delivery(int(p_id), int(robot_id))
            st.success(f"✅ Robot {robot_name} đã hoàn thành đơn #{p_id}")
    else:
        st.info("📭 Không có đơn thuốc nào đang giao.")

# -------------------------------
# 5️⃣ CRUD VẬN CHUYỂN
# -------------------------------
elif menu == "5️⃣ Quản lý vận chuyển (CRUD)":
    st.header("🧩 Quản lý dữ liệu vận chuyển robot")

    tab1, tab2, tab3 = st.tabs(["➕ Thêm", "✏️ Cập nhật", "🗑️ Xóa"])

    # ➕ Thêm
    with tab1:
        st.subheader("➕ Thêm vận chuyển mới")
        conn = get_connection()
        pres = pd.read_sql("SELECT prescription_id FROM Prescriptions", conn)
        robots = pd.read_sql("SELECT robot_id, name FROM Robots", conn)
        conn.close()
        if not pres.empty and not robots.empty:
            p_id = st.selectbox("Chọn đơn thuốc", pres["prescription_id"], key="add_pres")
            r_name = st.selectbox("Chọn robot", robots["name"], key="add_robot")
            r_id = int(robots.loc[robots["name"] == r_name, "robot_id"].values[0])
            assigned_by = st.text_input("Người giao nhiệm vụ")
            if st.button("💾 Thêm vận chuyển"):
                add_transport(int(p_id), int(r_id), assigned_by)
                st.success("✅ Đã thêm vận chuyển mới!")

    # ✏️ Cập nhật
    with tab2:
        st.subheader("✏️ Cập nhật trạng thái vận chuyển")
        df = get_delivery_history()
        if not df.empty:
            t_id = st.selectbox("Chọn ID vận chuyển", df["transport_id"])
            status = st.selectbox("Trạng thái mới", ["assigned", "in_progress", "completed", "failed"])
            if st.button("🔄 Cập nhật"):
                update_transport(int(t_id), status)
                st.success(f"✅ Đã cập nhật trạng thái vận chuyển #{t_id} thành '{status}'")
        else:
            st.info("❗ Không có bản ghi vận chuyển.")

    # 🗑️ Xóa
    with tab3:
        st.subheader("🗑️ Xóa vận chuyển")
        df = get_delivery_history()
        if not df.empty:
            t_id = st.selectbox("Chọn ID vận chuyển để xóa", df["transport_id"], key="del_t")
            if st.button("🗑️ Xác nhận xóa"):
                delete_transport(int(t_id))
                st.warning(f"❌ Đã xóa vận chuyển #{t_id}")
        else:
            st.info("❗ Không có bản ghi để xóa.")

# -------------------------------
# 6️⃣ LỊCH SỬ
# -------------------------------
elif menu == "6️⃣ Lịch sử giao thuốc":
    st.header("📜 Lịch sử giao thuốc")
    col1, col2 = st.columns(2)
    with col1:
        s_date = st.date_input("Từ ngày", value=None)
    with col2:
        e_date = st.date_input("Đến ngày", value=None)

    df = get_delivery_history(s_date, e_date)
    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info("❗ Không có dữ liệu trong khoảng thời gian này.")

# -------------------------------
# 7️⃣ BIỂU ĐỒ HOẠT ĐỘNG ROBOT
# -------------------------------
elif menu == "7️⃣ Biểu đồ hoạt động robot":
    st.header("📊 Hoạt động robot (lọc theo ngày)")
    col1, col2 = st.columns(2)
    with col1:
        s_date = st.date_input("Từ ngày", value=None)
    with col2:
        e_date = st.date_input("Đến ngày", value=None)

    df = get_robot_activity_chart(s_date, e_date)
    if df.empty:
        st.info("📊 Chưa có dữ liệu để thống kê.")
    else:
        fig, ax = plt.subplots(figsize=(7, 4))
        bars = ax.barh(df["robot_name"], df["deliveries"], color=plt.cm.Blues(range(len(df))))
        ax.bar_label(bars, labels=[f"{val}" for val in df["deliveries"]], padding=5)
        ax.set_xlabel("Số đơn thuốc đã giao")
        ax.set_ylabel("Tên robot")
        ax.set_title("Top robot hoạt động", fontsize=14, color="#003366")
        st.pyplot(fig)
