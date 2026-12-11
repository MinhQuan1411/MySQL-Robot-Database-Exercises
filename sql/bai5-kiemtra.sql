-- =========================
-- 1. Tạo CSDL (nếu chưa có)
-- =========================
CREATE DATABASE IF NOT EXISTS WAREHOUSE_ROBOT;
USE WAREHOUSE_ROBOT;

-- =========================
-- 2. Tạo bảng Performance
-- =========================
DROP TABLE IF EXISTS Performance;
CREATE TABLE Performance (
    id INT AUTO_INCREMENT PRIMARY KEY,     -- Khóa chính (mỗi bản ghi có mã định danh riêng)
    robot_id VARCHAR(10) NOT NULL,         -- Mã robot (ví dụ: R1, R2, R3...)
    task VARCHAR(50) NOT NULL,             -- Tên nhiệm vụ (Pick Item, Drop Item, Scan Zone...)
    start_time DATETIME NOT NULL,          -- Thời gian bắt đầu thực hiện task
    end_time DATETIME NOT NULL             -- Thời gian kết thúc task
);

-- =========================
-- 3. Chèn dữ liệu mẫu
-- =========================
INSERT INTO Performance (robot_id, task, start_time, end_time)
VALUES
('R1', 'Pick Item', '2025-09-01 08:00:00', '2025-09-01 08:03:00'),
('R1', 'Drop Item', '2025-09-01 08:05:00', '2025-09-01 08:08:00'),
('R2', 'Scan Zone', '2025-09-01 08:10:00', '2025-09-01 08:20:00');

-- =========================
-- 4. Ghi chú về khóa
-- =========================
-- Khóa chính: id
-- Khóa ngoại (nếu liên kết với bảng Robot khác):
--   FOREIGN KEY (robot_id) REFERENCES Robot(robot_id)
--   (chỉ thêm khi đã có bảng Robot)

-- =========================
-- 5. Câu truy vấn yêu cầu bài toán
-- =========================

-- (1) Tính thời gian trung bình 1 task của từng robot
SELECT 
    robot_id,
    AVG(TIMESTAMPDIFF(MINUTE, start_time, end_time)) AS avg_task_time_min
FROM Performance
GROUP BY robot_id;

-- (2) Tìm robot có hiệu suất cao nhất 
-- (hiệu suất cao nhất = thời gian trung bình 1 task thấp nhất)
SELECT 
    robot_id,
    AVG(TIMESTAMPDIFF(MINUTE, start_time, end_time)) AS avg_task_time_min
FROM Performance
GROUP BY robot_id
ORDER BY avg_task_time_min ASC
LIMIT 1;
