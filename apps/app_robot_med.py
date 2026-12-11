import streamlit as st
import mysql.connector
import pandas as pd

# =============================
# KẾT NỐI DATABASE
# =============================
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_MYSQL_PASSWORD",  # đổi mật khẩu MySQL của bạn
    database="hospital_robot_delivery"
)
cursor = conn.cursor(dictionary=True)

st.set_page_config(page_title="Hệ thống Robot Y tế", layout="wide")

# =============================
# HÀM TRUY VẤN TIỆN ÍCH
# =============================
def run_query(query, params=None):
    cursor.execute(query, params or ())
    return cursor.fetchall()

def execute_query(query, params=None):
    cursor.execute(query, params or ())
    conn.commit()

# =============================
# GIAO DIỆN CHÍNH
# =============================
st.title("🤖 HỆ THỐNG ROBOT Y TẾ VẬN CHUYỂN THUỐC")

tab1, tab2, tab3 = st.tabs(["📋 Danh sách đơn thuốc", "➕ Tạo đơn thuốc", "🚚 Theo dõi robot"])

# -----------------------------
# TAB 1: DANH SÁCH ĐƠN THUỐC
# -----------------------------
with tab1:
    st.header("📦 Danh sách đơn thuốc hiện tại")
    data = run_query("""
        SELECT p.prescription_id, pa.full_name AS bệnh_nhân, p.prescriber AS bác_sĩ,
               p.status AS trạng_thái, p.created_at AS thời_gian
        FROM Prescriptions p
        JOIN Patients pa ON p.patient_id = pa.patient_id
        ORDER BY p.created_at DESC
    """)
    st.dataframe(pd.DataFrame(data))

# -----------------------------
# TAB 2: TẠO ĐƠN THUỐC
# -----------------------------
with tab2:
    st.header("🩺 Tạo đơn thuốc mới cho bệnh nhân")

    # chọn bệnh nhân
    patients = run_query("SELECT patient_id, full_name FROM Patients")
    patient_dict = {p["full_name"]: p["patient_id"] for p in patients}
    selected_patient = st.selectbox("Chọn bệnh nhân:", list(patient_dict.keys()))

    # chọn thuốc
    meds = run_query("SELECT medicine_id, name, unit, stock_qty FROM Medicines")
    med_df = pd.DataFrame(meds)
    selected_meds = st.multiselect("Chọn thuốc:", med_df["name"].tolist())

    doses = {}
    if selected_meds:
        for med_name in selected_meds:
            qty = st.number_input(f"Số lượng cho {med_name}", min_value=1, max_value=100, value=5)
            dose = st.text_input(f"Hướng dẫn dùng cho {med_name}", "1 viên/lần, 2 lần/ngày")
            doses[med_name] = {"qty": qty, "dose": dose}

    prescriber = st.text_input("Bác sĩ kê đơn:", "BS. Nguyễn Minh Hoàng")

    if st.button("💾 Lưu đơn thuốc"):
        execute_query("INSERT INTO Prescriptions (patient_id, prescriber, status) VALUES (%s,%s,'pending')",
                      (patient_dict[selected_patient], prescriber))
        cursor.execute("SELECT LAST_INSERT_ID() AS id")
        pres_id = cursor.fetchone()["id"]

        for med_name, info in doses.items():
            med_id = int(med_df.loc[med_df["name"] == med_name, "medicine_id"].values[0])
            execute_query(
                "INSERT INTO PrescriptionItems (prescription_id, medicine_id, quantity, dose) VALUES (%s,%s,%s,%s)",
                (pres_id, med_id, info["qty"], info["dose"])
            )

        execute_query("UPDATE Prescriptions SET total_items=(SELECT COUNT(*) FROM PrescriptionItems WHERE prescription_id=%s)", (pres_id,))
        st.success(f"✅ Đã tạo đơn thuốc #{pres_id} cho bệnh nhân {selected_patient}")

# -----------------------------
# TAB 3: THEO DÕI ROBOT
# -----------------------------
with tab3:
    st.header("🚀 Theo dõi hoạt động robot")

    robots = run_query("SELECT robot_id, name, status FROM Robots")
    st.dataframe(pd.DataFrame(robots))

    pres_pending = run_query("SELECT prescription_id, prescriber, status FROM Prescriptions WHERE status IN ('pending','prepared')")
    pres_map = {str(p["prescription_id"]): p["prescription_id"] for p in pres_pending}
    robot_map = {r["name"]: r["robot_id"] for r in robots}

    selected_pres = st.selectbox("Chọn đơn thuốc cần giao:", list(pres_map.keys()))
    selected_robot = st.selectbox("Chọn robot thực hiện:", list(robot_map.keys()))
    assigned_by = st.text_input("Người phân công:", "Dược sĩ A")

    if st.button("🚚 Giao thuốc"):
        try:
            cursor.callproc("assignTransport", (pres_map[selected_pres], robot_map[selected_robot], assigned_by))
            conn.commit()
            st.success(f"🤖 Robot {selected_robot} đang giao đơn thuốc #{selected_pres}")
        except mysql.connector.Error as e:
            st.error(f"Lỗi khi giao thuốc: {e}")

    # Xem log vận chuyển
    st.subheader("📊 Lịch sử vận chuyển")
    logs = run_query("""
        SELECT t.transport_id, r.name AS robot, t.prescription_id, t.status, t.started_at, t.finished_at
        FROM TransportLogs t
        JOIN Robots r ON t.robot_id = r.robot_id
        ORDER BY t.created_at DESC
    """)
    st.dataframe(pd.DataFrame(logs))
