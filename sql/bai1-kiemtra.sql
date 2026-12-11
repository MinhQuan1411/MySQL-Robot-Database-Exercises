-- ====================================================
-- 1️⃣ XÓA DATABASE CŨ (NẾU CÓ) VÀ TẠO MỚI
-- ====================================================
DROP DATABASE IF EXISTS ROBOT_SYSTEM;
CREATE DATABASE ROBOT_SYSTEM;
USE ROBOT_SYSTEM;

-- ====================================================
-- 2️⃣ TẠO CÁC BẢNG
-- ====================================================

-- 🦾 BẢNG ROBOT
-- 👉 Lưu thông tin cơ bản của từng robot
CREATE TABLE Robot (
    robot_id VARCHAR(10) PRIMARY KEY,  -- 🔹 KHÓA CHÍNH: Định danh duy nhất cho từng Robot
    name VARCHAR(100) NOT NULL,        -- Tên Robot
    type VARCHAR(50),                  -- Loại Robot (AGV, Drone, Arm,...)
    year INT                           -- Năm sản xuất
);

-- 🧠 BẢNG SENSOR
-- 👉 Lưu thông tin cảm biến gắn trên từng Robot
CREATE TABLE Sensor (
    sensor_id VARCHAR(10) PRIMARY KEY,     -- 🔹 KHÓA CHÍNH: Định danh duy nhất cho mỗi Sensor
    type VARCHAR(50),                      -- Loại cảm biến (Temp, Lidar, Camera,...)
    robot_id VARCHAR(10),                  -- 🔸 KHÓA NGOẠI: Tham chiếu đến Robot(robot_id)
    value VARCHAR(50),                     -- Giá trị cảm biến hiện tại
    timestamp DATETIME,                    -- Thời điểm đọc dữ liệu
    FOREIGN KEY (robot_id) REFERENCES Robot(robot_id)
        ON UPDATE CASCADE                  -- Nếu mã robot đổi → sensor tự đổi theo
        ON DELETE CASCADE                  -- Nếu robot bị xóa → sensor cũng bị xóa
);

-- 👨‍🔧 BẢNG OPERATOR
-- 👉 Lưu thông tin người vận hành hệ thống
CREATE TABLE Operator (
    op_id VARCHAR(10) PRIMARY KEY,         -- 🔹 KHÓA CHÍNH: Mã định danh cho mỗi người vận hành
    name VARCHAR(100),                     -- Tên người vận hành
    shift VARCHAR(50)                      -- Ca làm việc (Ca sáng, Ca chiều, Ca đêm)
);

-- 📊 BẢNG DATALOG
-- 👉 Lưu lịch sử dữ liệu cảm biến theo thời gian
CREATE TABLE DataLog (
    log_id VARCHAR(10) PRIMARY KEY,        -- 🔹 KHÓA CHÍNH: Định danh duy nhất cho mỗi bản ghi log
    robot_id VARCHAR(10),                  -- 🔸 KHÓA NGOẠI: Tham chiếu đến Robot(robot_id)
    sensor_id VARCHAR(10),                 -- 🔸 KHÓA NGOẠI: Tham chiếu đến Sensor(sensor_id)
    timestamp DATETIME,                    -- Thời điểm ghi log
    value VARCHAR(50),                     -- Giá trị đo được
    FOREIGN KEY (robot_id) REFERENCES Robot(robot_id)
        ON UPDATE CASCADE                  -- Nếu robot đổi mã → log tự cập nhật
        ON DELETE CASCADE,                 -- Nếu robot bị xóa → log cũng bị xóa
    FOREIGN KEY (sensor_id) REFERENCES Sensor(sensor_id)
        ON UPDATE CASCADE                  -- Nếu sensor đổi mã → log tự cập nhật
        ON DELETE CASCADE                  -- Nếu sensor bị xóa → log cũng bị xóa
);

-- ====================================================
-- 3️⃣ THÊM DỮ LIỆU MẪU
-- ====================================================

-- 🔸 Dữ liệu Robot
INSERT INTO Robot (robot_id, name, type, year) VALUES
('R1', 'AlphaBot', 'AGV', 2023),
('R2', 'BetaBot', 'Drone', 2024),
('R3', 'GammaBot', 'Arm', 2025);

-- 🔸 Dữ liệu Sensor
INSERT INTO Sensor (sensor_id, type, robot_id, value, timestamp) VALUES
('S1', 'Temp', 'R1', '28.5', '2025-09-01 08:00:00'),
('S2', 'Camera', 'R2', 'N/A', '2025-09-01 08:05:00'),
('S3', 'Lidar', 'R3', '15.7', '2025-09-01 08:10:00'),
('S4', 'Pressure', 'R1', '101.3', '2025-09-01 08:15:00');

-- 🔸 Dữ liệu Operator (không dấu)
INSERT INTO Operator (op_id, name, shift) VALUES
('O1', 'Minh Quan', 'Ca sang'),
('O2', 'Hong Anh', 'Ca chieu'),
('O3', 'Tuan Kiet', 'Ca dem');

-- 🔸 Dữ liệu DataLog
INSERT INTO DataLog (log_id, robot_id, sensor_id, timestamp, value) VALUES
('L1', 'R1', 'S1', '2025-09-01 08:00:00', '28.5'),
('L2', 'R1', 'S4', '2025-09-01 08:20:00', '101.3'),
('L3', 'R2', 'S2', '2025-09-01 08:25:00', 'N/A'),
('L4', 'R3', 'S3', '2025-09-01 08:30:00', '15.7'),
('L5', 'R1', 'S1', '2025-09-01 08:35:00', '29.0');

-- ====================================================
-- 4️⃣ TRUY VẤN KIỂM TRA DỮ LIỆU
-- ====================================================

-- 🟢 Xem toàn bộ Robot
SELECT * FROM Robot;

-- 🟢 Xem toàn bộ Sensor kèm Robot liên kết
SELECT s.sensor_id, s.type AS sensor_type, r.name AS robot_name, s.value, s.timestamp
FROM Sensor s
JOIN Robot r ON s.robot_id = r.robot_id;

-- 🟢 Xem toàn bộ DataLog (liên kết 3 bảng)
SELECT d.log_id, r.name AS robot_name, s.type AS sensor_type, d.value, d.timestamp
FROM DataLog d
JOIN Robot r ON d.robot_id = r.robot_id
JOIN Sensor s ON d.sensor_id = s.sensor_id
ORDER BY d.timestamp;

-- 🟢 Xem danh sách Operator
SELECT * FROM Operator;

-- 🟢 Thống kê số lượng log theo từng Robot
SELECT r.name AS Robot, COUNT(d.log_id) AS TotalLogs
FROM DataLog d
JOIN Robot r ON d.robot_id = r.robot_id
GROUP BY r.name;

-- ====================================================
-- ✅ TÓM TẮT KHÓA CHÍNH / KHÓA NGOẠI
-- ====================================================
-- Robot:   PK = robot_id
-- Sensor:  PK = sensor_id,  FK = robot_id → Robot(robot_id)
-- Operator:PK = op_id
-- DataLog: PK = log_id,     FK1 = robot_id → Robot(robot_id), FK2 = sensor_id → Sensor(sensor_id)
