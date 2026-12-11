-- 1. Chọn hoặc tạo database
CREATE DATABASE IF NOT EXISTS ROBOT_SYSTEM;
USE ROBOT_SYSTEM;

-- 2. Xóa bảng nếu đã tồn tại để tránh lỗi
DROP TABLE IF EXISTS RouteLog;

-- 3. Tạo bảng RouteLog
CREATE TABLE RouteLog (
    log_id INT AUTO_INCREMENT PRIMARY KEY,   -- Mã bản ghi duy nhất
    robot_id VARCHAR(10) NOT NULL,           -- ID của robot
    op_id VARCHAR(10) NOT NULL,              -- ID của operator (người vận hành)
    location VARCHAR(50) NOT NULL,           -- Khu vực robot đang ở
    timestamp DATETIME NOT NULL              -- Thời điểm ghi nhận
);

-- 4. (Tuỳ chọn) Thêm dữ liệu mẫu
INSERT INTO RouteLog (robot_id, op_id, location, timestamp)
VALUES
('R1', 'O1', 'Zone A', '2025-09-01 08:00:00'),
('R1', 'O1', 'Zone B', '2025-09-01 08:10:00'),
('R2', 'O2', 'Zone C', '2025-09-01 08:15:00');

SELECT * FROM RouteLog;
