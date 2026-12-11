
-- ====================================================
-- 4️TRUY VẤN KIỂM TRA DỮ LIỆU
-- ====================================================

-- Xem toàn bộ Robot
SELECT * FROM Robot;

-- Xem toàn bộ Sensor và Robot liên kết
SELECT s.sensor_id, s.type AS sensor_type, r.name AS robot_name, s.value, s.timestamp
FROM Sensor s
JOIN Robot r ON s.robot_id = r.robot_id;

-- Xem toàn bộ DataLog (liên kết 3 bảng)
SELECT d.log_id, r.name AS robot_name, s.type AS sensor_type, d.value, d.timestamp
FROM DataLog d
JOIN Robot r ON d.robot_id = r.robot_id
JOIN Sensor s ON d.sensor_id = s.sensor_id
ORDER BY d.timestamp;

-- Xem danh sách Operator
SELECT * FROM Operator;

-- Thống kê số lượng log theo từng robot
SELECT r.name AS Robot, COUNT(d.log_id) AS TotalLogs
FROM DataLog d
JOIN Robot r ON d.robot_id = r.robot_id
GROUP BY r.name;