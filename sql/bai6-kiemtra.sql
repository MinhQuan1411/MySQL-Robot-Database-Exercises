-- ====================================
-- 1️⃣ CẤU HÌNH VÀ TẠO DATABASE
-- ====================================

-- Cho phép MySQL đọc file CSV cục bộ
SET GLOBAL local_infile = 1;

-- Tạo mới database
DROP DATABASE IF EXISTS ROBOT_ROUTE_DB;
CREATE DATABASE ROBOT_ROUTE_DB
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE ROBOT_ROUTE_DB;

-- ====================================
-- 2️⃣ TẠO CÁC BẢNG CHUẨN HÓA
-- ====================================

-- Xóa bảng cũ nếu tồn tại
DROP TABLE IF EXISTS RouteLog;
DROP TABLE IF EXISTS TempRoute;
DROP TABLE IF EXISTS Operator;
DROP TABLE IF EXISTS Robot;

-- Bảng Robot
CREATE TABLE Robot (
    robot_id VARCHAR(10) PRIMARY KEY,
    robot_name VARCHAR(100) NOT NULL
);

-- Bảng Operator
CREATE TABLE Operator (
    op_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- Bảng RouteLog (ghi lịch sử hoạt động)
CREATE TABLE RouteLog (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    robot_id VARCHAR(10),
    op_id INT,
    location VARCHAR(50),
    timestamp DATETIME,
    FOREIGN KEY (robot_id) REFERENCES Robot(robot_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (op_id) REFERENCES Operator(op_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

-- Bảng tạm để nạp dữ liệu CSV gốc
CREATE TABLE TempRoute (
    robot_id VARCHAR(10),
    robot_name VARCHAR(100),
    location VARCHAR(50),
    operator VARCHAR(100),
    timestamp DATETIME
);

-- ====================================
-- 3️⃣ NẠP DỮ LIỆU TỪ FILE CSV
-- ====================================
-- ⚠️ Nếu bạn thấy lỗi “secure_file_priv”, hãy COPY file CSV vào:
--    👉 C:\ProgramData\MySQL\MySQL Server 8.0\Uploads\
--    rồi đổi đường dẫn ở dưới cho đúng.

-- ✅ Cách 1: Nếu file nằm trong thư mục cho phép
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/RobotRoute.csv'
INTO TABLE TempRoute
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' 
OPTIONALLY ENCLOSED BY '"' 
LINES TERMINATED BY '\r\n'
IGNORE 1 ROWS
(robot_id, robot_name, location, operator, timestamp);

-- ✅ Cách 2 (chỉ dùng nếu bạn đã bật local_infile = 1 **và** secure_file_priv trống):
-- LOAD DATA LOCAL INFILE 'C:/Users/Admin/OneDrive/Documents/RobotRoute.csv'
-- INTO TABLE TempRoute
-- CHARACTER SET utf8mb4
-- FIELDS TERMINATED BY ',' 
-- OPTIONALLY ENCLOSED BY '"' 
-- LINES TERMINATED BY '\r\n'
-- IGNORE 1 ROWS
-- (robot_id, robot_name, location, operator, timestamp);

-- Nếu vẫn lỗi, thử đổi '\r\n' thành '\n'

-- ====================================
-- 4️⃣ CHUYỂN DỮ LIỆU SANG CÁC BẢNG CHUẨN HÓA
-- ====================================

-- 4.1. Thêm Robot (loại bỏ trùng lặp)
INSERT IGNORE INTO Robot (robot_id, robot_name)
SELECT DISTINCT TRIM(robot_id), TRIM(robot_name)
FROM TempRoute
WHERE robot_id IS NOT NULL AND TRIM(robot_id) <> '';

-- 4.2. Thêm Operator (loại bỏ trùng lặp)
INSERT IGNORE INTO Operator (name)
SELECT DISTINCT TRIM(operator)
FROM TempRoute
WHERE operator IS NOT NULL AND TRIM(operator) <> '';

-- 4.3. Ghi log hoạt động, liên kết giữa Robot và Operator
INSERT INTO RouteLog (robot_id, op_id, location, timestamp)
SELECT 
    TRIM(t.robot_id),
    o.op_id,
    TRIM(t.location),
    t.timestamp
FROM TempRoute t
JOIN Operator o ON TRIM(t.operator) = o.name
JOIN Robot r ON TRIM(t.robot_id) = r.robot_id;

-- ====================================
-- 5️⃣ KIỂM TRA KẾT QUẢ
-- ====================================

-- Danh sách Robot
SELECT * FROM Robot;

-- Danh sách Operator
SELECT * FROM Operator;

-- Toàn bộ nhật ký hoạt động
SELECT rl.log_id, r.robot_name, o.name AS operator_name, rl.location, rl.timestamp
FROM RouteLog rl
JOIN Robot r ON rl.robot_id = r.robot_id
JOIN Operator o ON rl.op_id = o.op_id
ORDER BY rl.timestamp;
