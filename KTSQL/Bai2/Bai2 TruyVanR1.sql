
-- (bôi đen dòng cần dùng để truy vấn)

-- tất cả vị trí R1 đi qua trong ngày (trùng)
SELECT robot_id, robot_name, location, operator, timestamp
FROM RobotRoute
WHERE robot_id = 'R1'
  AND timestamp >= '2025-09-01 00:00:00'
  AND timestamp <  '2025-09-02 00:00:00'
ORDER BY timestamp;

-- tất cả vị trí R1 đi qua trong ngày (bỏ trùng)
SELECT DISTINCT location
FROM RobotRoute
WHERE robot_id = 'R1'
  AND timestamp >= '2025-09-01 00:00:00'
  AND timestamp <  '2025-09-02 00:00:00'
ORDER BY location;

-- Lộ trình rút gọn: mỗi vị trí lấy lần đầu R1 ghé trong ngày (giữ thứ tự thời gian)
SELECT location, MIN(timestamp) AS first_time
FROM RobotRoute
WHERE robot_id = 'R1'
  AND timestamp >= '2025-09-01 00:00:00'
  AND timestamp <  '2025-09-02 00:00:00'
GROUP BY location
ORDER BY first_time;
