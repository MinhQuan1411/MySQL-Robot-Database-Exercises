# MySQL Robot Database Exercises – Thiết kế CSDL, truy vấn, 3NF, BLOB, Stored Procedure & Streamlit

Tổng hợp bài thực hành, bài kiểm tra và đề thi môn **Cơ sở dữ liệu (MySQL 8)** theo chủ đề **robot**: robot cảm biến, robot kho vận, robot y tế giao thuốc, robot phân loại pin. Ngoài ra có một số bài cơ bản (sinh viên, giáo viên, trái cây, hoa lan). Nội dung trải từ **DDL/DML cơ bản**, **khoá ngoại, CHECK, ENUM, INDEX**, **JOIN / GROUP BY / subquery**, **LOAD DATA CSV**, **chuẩn hoá 3NF và migrate dữ liệu**, **lưu ảnh dạng BLOB**, đến **VIEW, Stored Procedure, SIGNAL** và **giao diện web Streamlit** kết nối MySQL.

---

## 👥 Sinh viên thực hiện

| STT | Họ và tên | GitHub |
|:-:|---|---|
| 1 | Lại Đỗ Minh Quân | [@MinhQuan1411](https://github.com/MinhQuan1411) |
| 2 | Nguyễn Vũ Thanh | [@JustStarbon112](https://github.com/JustStarbon112) |
| 3 | Hồ Ấn Triệu | [@HoAnTrieu](https://github.com/HoAnTrieu) |
| 4 | Nguyễn Thị Thủy Tiên | [@ohgum998-max](https://github.com/ohgum998-max) |

## 🧩 Sơ đồ khối hệ thống

```mermaid
flowchart LR
    subgraph SRC["📜 Script SQL"]
        S1["sql/*.sql<br/>DDL · DML · CHECK · ENUM · INDEX<br/>JOIN · VIEW · PROCEDURE"]
        S2["KTSQL/Bai1 – Bai7<br/>hệ thống giám sát robot · 3NF"]
    end
    subgraph GEN["🐍 Python sinh / nạp dữ liệu"]
        G1["csvGEN.py<br/>1 000 dòng RobotRoute"]
        G2["imageDOWN.py · genCSV.py<br/>200 ảnh robot"]
        G3["importIMGtoTABLE.py<br/>LONGBLOB + mime_type"]
    end
    DB[("🗄️ MySQL 8<br/>ROBOT_SYSTEM · ROBOT_ROUTE_DB<br/>hospital_robot_system · …")]
    subgraph APP["🖥️ Ứng dụng Streamlit"]
        A1["apps/*.py<br/>robot y tế · hoa lan · truy vấn"]
        A2["KTSQL/Bai7/WebUInhom7DB.py<br/>SQLAlchemy · Altair · ảnh BLOB"]
    end
    S1 & S2 -->|"Workbench / CLI"| DB
    G1 -->|"Import CSV · LOAD DATA INFILE"| DB
    G2 --> G3 -->|"INSERT BLOB"| DB
    DB -->|"mysql-connector / SQLAlchemy"| A1 & A2

    classDef input fill:#E3F2FD,stroke:#1E88E5,stroke-width:2px,color:#0D47A1
    classDef ctrl fill:#E8F5E9,stroke:#43A047,stroke-width:2px,color:#1B5E20
    classDef comm fill:#FFF8E1,stroke:#F9A825,stroke-width:2px,color:#E65100
    classDef proc fill:#EDE7F6,stroke:#5E35B1,stroke-width:2px,color:#311B92
    classDef store fill:#E0F7FA,stroke:#00ACC1,stroke-width:2px,color:#006064
    classDef out fill:#FFEBEE,stroke:#E53935,stroke-width:2px,color:#B71C1C
    class S1,S2 input
    class G1,G2,G3 proc
    class DB store
    class A1,A2 out
    style SRC fill:#F8FAFC,stroke:#94A3B8,stroke-width:1px,stroke-dasharray:5 3,color:#334155
    style GEN fill:#F8FAFC,stroke:#94A3B8,stroke-width:1px,stroke-dasharray:5 3,color:#334155
    style APP fill:#F8FAFC,stroke:#94A3B8,stroke-width:1px,stroke-dasharray:5 3,color:#334155
```

<sub>🟦 Đầu vào / cảm biến · 🟩 Vi điều khiển / bộ điều khiển · 🟨 Truyền thông · 🟪 Xử lý / AI · 🩵 Lưu trữ / Cloud · 🟥 Đầu ra / cơ cấu chấp hành</sub>

## 1. Cấu trúc

```
sql/      # bài thực hành, kiểm tra, đề thi (mỗi file tự tạo CSDL riêng)
apps/     # ứng dụng Streamlit kết nối MySQL
KTSQL/    # bài kiểm tra tổng hợp 7 phần (Bai1 … Bai7) về hệ thống giám sát robot
```

### `sql/`
| File | CSDL | Nội dung chính |
|---|---|---|
| `baimodau.sql`, `bai1.sql` | `bai2`, `TruongHoc` | Làm quen: CREATE/INSERT/SELECT (GiaoVien, SinhVien, MonHoc) |
| `FRUIT.sql`, `Image.sql` | `FRUIT`, `hinh_anh` | Bảng đơn, lưu đường dẫn ảnh |
| `Robots.sql`, `Robot_5table.sql` | `Robot`, `ROBOT_TABLE` | 5 bảng Robots, Tasks, Sensors, Algorithms, RobotLogs, có **CHECK** và khoá ngoại |
| `ThucHanhCoSoDL.sql` | `DoanhNghiepRobot` | Quan hệ n–n Robot ↔ DuAn qua bảng ThamGia, JOIN + GROUP BY |
| `bai1-kiemtra.sql`, `KtB1.sql` | `ROBOT_SYSTEM`, `Robot_KT_B1` | Robot, Sensor, Operator, DataLog; truy vấn thống kê theo robot và cảm biến |
| `bai3-kiemtra.sql` | — | RobotCommand: lệnh giữa các robot (2 khoá ngoại vào cùng bảng Robot) |
| `bai5-kiemtra.sql` | `WAREHOUSE_ROBOT` | Bảng Performance, thống kê hiệu suất robot kho |
| `bai6-kiemtra.sql` | `ROBOT_ROUTE_DB` | **LOAD DATA INFILE** CSV hành trình vào bảng tạm, tách ra Robot / Operator / RouteLog |
| `bai7-kiemtra.sql`, `bai7-ketnoiLan.sql` | `ROBOT_SYSTEM` | RouteLog, dùng khi kết nối MySQL qua mạng LAN |
| `PhanLoaiPinRobot.sql` | — | Truy vấn phân loại pin robot (JOIN) |
| **`De10-KiemtraSQL.sql`** | `hospital_robot_system` | **Đề 10 – Robot y tế giao thuốc**: 6 bảng (Patients, Medicines, Robots, Prescriptions, PrescriptionItems, TransportLogs) với ENUM trạng thái; **procedure `assignTransport`** (kiểm tra đơn và robot, `SIGNAL` lỗi khi robot bận) và **`completeTransport`**; **VIEW `v_transport_history`** |
| `face_ai_system.sql` | `face_ai_system` | Sinh viên, dữ liệu khuôn mặt (đường dẫn ảnh + encoding), `system_status`; **VIEW `view_labview`** cho LabVIEW đọc và **procedure `update_system`** |
| `LuuTruNhanDangKhuonMat.sql` | `FACE_RECOGNITION` | Operator + FaceLog cho hệ thống nhận diện khuôn mặt |

### `KTSQL/` – Bài kiểm tra tổng hợp "Hệ thống giám sát robot"
| Phần | Nội dung |
|---|---|
| **Bai1** | Robot, Sensor, Operator, DataLog với khoá ngoại; truy vấn JOIN và thống kê |
| **Bai2** | `RobotRoute` (1 000 dòng do `csvGEN.py` sinh ngẫu nhiên: 3 robot, 8 khu vực, 3 operator), import CSV bằng Workbench (`huong Dan import.docx`), truy vấn theo khu vực và thời gian |
| **Bai3** | `RobotCommand` + **INDEX phức hợp** `(sender_id, receiver_id, timestamp)` để tăng tốc lọc |
| **Bai4** | `ImageData`. `imageDOWN.py` tải 200 ảnh robot (RoboHash / LoremFlickr), `genCSV.py` sinh metadata, `importIMGtoTABLE.py` tự thêm cột `mime_type` + **`LONGBLOB`** rồi nạp ảnh. Kèm bài so sánh **lưu đường dẫn và lưu BLOB** (`So_sanh_luu_anh_DB_robot_kho_van.docx`) |
| **bai5** | Bảng Performance, truy vấn GROUP BY |
| **Bai6** | **Chuẩn hoá 3NF**: tách bảng phẳng `RobotRoute` thành `Robot`, `Operator`, `RouteLog`; script migrate dùng `INSERT … SELECT`, `ON DUPLICATE KEY UPDATE`, `INSERT IGNORE` |
| **Bai7** | **`WebUInhom7DB.py`**: dashboard Streamlit + SQLAlchemy đọc `secrets.toml`. Có tổng quan, theo dõi từng robot, biểu đồ Altair số lần qua từng khu vực và hành trình theo thời gian; xem từng bảng có lọc; **xem ảnh BLOB phân trang 10 ảnh/trang** |

### `apps/` – Ứng dụng Streamlit
| File | CSDL | Chức năng |
|---|---|---|
| `hospital_robot_app.py` | `hospital_robot_system` | Nhập bệnh nhân, kê đơn (nhiều thuốc + liều), giao robot (`callproc assignTransport`), hoàn tất giao, sửa/xoá log, lịch sử theo ngày, biểu đồ số chuyến của từng robot |
| `hospital_robot_app1.py` | `hospital_robot_system` | Bản giao diện có ảnh nền, lịch sử đọc từ VIEW **có phân trang** |
| `app_robot_med.py` | `hospital_robot_delivery` | 3 tab: danh sách đơn, tạo đơn, theo dõi và giao robot |
| `TruyVanDuLieu.py` | `ORCHID` | "ORCHID SQL Explorer": 4 truy vấn cơ bản + 3 nâng cao về hoa lan, có tham số (ngưỡng giá, top N) |
| `hoa_lan_app.py` | `my_data` | Xem và lọc dữ liệu hoa lan theo màu, giá, tên |

## 2. Cài đặt và chạy
```bash
mysql -u root -p < sql/De10-KiemtraSQL.sql          # hoặc mở bằng MySQL Workbench → Execute
pip install streamlit mysql-connector-python pandas matplotlib sqlalchemy altair requests
# sửa YOUR_MYSQL_PASSWORD trong file app (hoặc dùng biến môi trường)
streamlit run apps/hospital_robot_app.py

# Bai7: copy secrets.toml.example → secrets.toml rồi điền thông tin
streamlit run KTSQL/Bai7/WebUInhom7DB.py
# Bai4: tải lại ảnh rồi nạp BLOB
python KTSQL/Bai4/imageDOWN/imageDOWN.py && python KTSQL/Bai4/imageDOWN/importIMGtoTABLE.py
```

> **Đã che hoặc ẩn danh trước khi đưa lên:**
> - mật khẩu MySQL trong 5 file Python → `YOUR_MYSQL_PASSWORD`;
> - `secrets.toml` → chỉ có file `.example`;
> - họ tên, ngày sinh, địa chỉ, MSSV trong `LuuTruNhanDangKhuonMat.sql` và `face_ai_system.sql` → dữ liệu mẫu (`Nguyen Van A`, `SV0001`…).
>
> **Không đưa lên:**
> - 200 ảnh robot (tải lại bằng script);
> - thư mục `.venv`, file nén 150 MB, báo cáo nhóm.

## 3. Ưu điểm
- **Lộ trình kiến thức đầy đủ**: từ DDL/DML cơ bản đến ràng buộc, chỉ mục, chuẩn hoá, lưu trữ nhị phân, procedure/view, và ứng dụng web thật.
- Thiết kế bám nghiệp vụ robot: **ENUM vòng đời trạng thái** (đơn thuốc: pending → delivering → delivered; robot: idle ↔ delivering), log vận chuyển có thời gian bắt đầu và kết thúc.
- **Ràng buộc nghiệp vụ đặt trong CSDL**: `assignTransport` kiểm tra đơn và robot tồn tại, chặn robot đang bận bằng `SIGNAL SQLSTATE '45000'`.
- Bài 3NF có **script migrate** từ bảng phẳng sang bảng chuẩn hoá, giữ được dữ liệu cũ. Bài BLOB có phân tích ưu nhược điểm của path và BLOB.
- App Streamlit dùng **truy vấn tham số hoá** (`%s`), dùng `callproc` để tái sử dụng logic trong CSDL. Dashboard Bai7 đọc cấu hình từ `secrets.toml`, có phân trang và biểu đồ.
- Dữ liệu mô phỏng sinh bằng script (`csvGEN.py`, `genCSV.py`), dễ tái tạo.

## 4. Nhược điểm / hạn chế
1. **Mật khẩu ghi thẳng trong code** ở bản gốc (đã che trong repo), và đều dùng tài khoản `root`.
2. Procedure `assignTransport` / `completeTransport` cập nhật **nhiều bảng mà không có transaction** (`START TRANSACTION … COMMIT`) và không khoá dòng (`SELECT … FOR UPDATE`). Hai người giao cùng lúc có thể gán **một robot cho hai đơn**.
3. Kê đơn **không trừ tồn kho** (`stock_qty`) và không kiểm tra số lượng thuốc còn lại.
4. Nhiều file tạo **cùng tên CSDL** (`ROBOT_SYSTEM`, `FACE_RECOGNITION1`…) với `DROP DATABASE`, nên chạy file này sẽ xoá dữ liệu của bài khác. Chưa có thứ tự chạy hay migration rõ ràng.
5. `LOAD DATA INFILE` dùng **đường dẫn tuyệt đối** `C:/ProgramData/MySQL/...` và cần chỉnh `secure_file_priv` / `local_infile`.
6. `hospital_robot_app1.py` dùng ảnh nền `hospital_bg.jpg` **không có trong thư mục**. Các app mở kết nối mới mỗi lần gọi, không có connection pool hay cache.
7. Một số bài lưu **dữ liệu khuôn mặt và thông tin cá nhân** mà không mã hoá hay phân quyền. `face_encoding` lưu dạng chuỗi văn bản (`'0.123,0.456,…'`), không truy vấn được.
8. Chưa có **index** cho các cột lọc thường dùng (thời gian, trạng thái) ở phần lớn bảng, ngoại trừ Bai3. Chưa có kiểm thử dữ liệu (ràng buộc thời gian kết thúc ≥ thời gian bắt đầu…).

## 5. Hướng khắc phục & tối ưu
- Tạo **user MySQL riêng với quyền tối thiểu** (`GRANT SELECT, INSERT, UPDATE, EXECUTE ON hospital_robot_system.*`). Đọc mật khẩu từ `.env` / `st.secrets`.
- Bọc procedure trong **transaction + `SELECT … FOR UPDATE`**, kèm `DECLARE EXIT HANDLER FOR SQLEXCEPTION ROLLBACK`. Thêm **trigger trừ tồn kho** khi đơn chuyển sang `delivering`, và `CHECK (finished_at >= started_at)`.
- Thêm **index** `(status)`, `(robot_id, started_at)`, `(timestamp)`. Kiểm tra bằng `EXPLAIN`. Partition log theo tháng khi dữ liệu lớn.
- Mỗi bài dùng **tên CSDL riêng**, thêm `README`/`run_all.sql` theo thứ tự. Dùng migration (Flyway, Alembic) thay cho `DROP DATABASE`.
- Lưu ảnh theo **đường dẫn tương đối + checksum** (theo chính kết luận của Bai4), chỉ lưu BLOB cho thumbnail. Lưu face encoding dạng `BLOB`/`JSON`, hoặc dùng vector DB.
- App: dùng `@st.cache_resource` cho kết nối, connection pool, xử lý lỗi thân thiện. Thêm đăng nhập và phân quyền (bác sĩ / điều phối / admin). Tách tầng truy cập dữ liệu (repository) khỏi giao diện.

## 🔐 Lỗ hổng còn tồn tại & hướng khắc phục (dành cho người tải về sử dụng)

> Đánh giá tĩnh mã nguồn ngày 13/12/2026. Dự án phục vụ **học tập**, chưa được kiểm thử bảo mật để dùng trong môi trường thật. Nếu tải về sử dụng, hãy đọc bảng dưới và khắc phục các mục 🔴 trước khi triển khai.

| # | Lỗ hổng | Vị trí | Mức | Rủi ro | Cách khắc phục |
|:-:|---|---|:-:|---|---|
| 1 | Nhiều script `DROP DATABASE IF EXISTS …` | `sql/*.sql`, `KTSQL/Bai1/BAI1.sql`, `KTSQL/Bai6/…` | 🔴 Cao | Chạy nhầm trên máy đã có CSDL trùng tên (`ROBOT_SYSTEM`, `FRUIT`, `face_ai_system`…) sẽ mất dữ liệu | Sao lưu bằng `mysqldump` trước khi chạy; đổi tên CSDL nếu trùng |
| 2 | Kết nối MySQL bằng `root`, có file để mật khẩu rỗng | `apps/hoa_lan_app.py`, `apps/*.py` (`YOUR_MYSQL_PASSWORD`) | 🔴 Cao | `root` có toàn quyền; điền mật khẩu thật vào code rồi commit sẽ lộ mật khẩu | Dùng `st.secrets`/biến môi trường như `apps/TruyVanDuLieu.py` và `KTSQL/Bai7/secrets.toml.example`; tạo user riêng quyền hạn chế |
| 3 | Streamlit lắng nghe trên mọi địa chỉ mạng | `streamlit run …` (mặc định) | 🟠 Trung bình | Ai cùng mạng LAN mở được địa chỉ *Network URL* là dùng được giao diện, không cần đăng nhập | Chạy `streamlit run app.py --server.address 127.0.0.1`; nếu cần chia sẻ, đặt sau reverse proxy có đăng nhập |
| 4 | Ghép tên bảng/cột vào câu SQL | `KTSQL/Bai7/WebUInhom7DB.py` (`get_distinct`, câu `SELECT` động) | 🟡 Thấp | Hiện tên bảng/cột lấy từ `INFORMATION_SCHEMA` nên an toàn; nếu đổi sang nhận từ người dùng sẽ thành SQL injection | Giữ whitelist từ schema, escape dấu `` ` ``; giá trị luôn dùng tham số `%s` (code đã làm đúng) |
| 5 | Tìm kiếm dùng biểu thức chính quy | `apps/hoa_lan_app.py` (`str.contains(search_name)`) | 🟡 Thấp | Nhập ký tự đặc biệt như `(` làm ứng dụng báo lỗi | Dùng `str.contains(search_name, regex=False)` |
| 6 | Script tải ảnh từ Internet | `KTSQL/Bai4/imageDOWN/imageDOWN.py` | 🟡 Thấp | URL trong CSV trỏ sai/giả có thể tải file không phải ảnh vào BLOB | Kiểm tra `Content-Type` và kích thước trước khi lưu; chỉ tải từ domain tin cậy |

### ✅ Checklist trước khi chạy

- [ ] Sao lưu CSDL trước khi chạy file `.sql`.
- [ ] Copy `secrets.toml.example` → `secrets.toml` và **không commit** file này.
- [ ] Dùng user MySQL riêng thay vì `root`.

---
*Bài thực hành và kiểm tra môn Cơ sở dữ liệu · MySQL 8, MySQL Workbench, Python (mysql-connector, SQLAlchemy), Streamlit, Altair, Matplotlib.*
