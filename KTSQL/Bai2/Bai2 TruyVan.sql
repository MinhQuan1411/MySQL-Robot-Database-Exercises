
-- Truy vấn tất cả lệnh R1 gửi cho R2 trong ngày 2025-09-01.
SELECT 
    a.robot_id      AS sender_robot,
    a.robot_name    AS sender_name,
    a.location      AS sender_location,
    a.operator      AS sender_operator,
    b.robot_id      AS receiver_robot,
    b.robot_name    AS receiver_name,
    b.location      AS receiver_location,
    b.operator      AS receiver_operator,
    a.timestamp     AS send_time,
    b.timestamp     AS receive_time
FROM RobotRoute a
JOIN RobotRoute b 
     ON DATE(a.timestamp) = DATE(b.timestamp)      -- cùng ngày
     AND DATE(a.timestamp) = '2025-09-01'
     AND a.robot_id = 'R1'                         -- người gửi
     AND b.robot_id = 'R2'                         -- người nhận
     AND a.timestamp <= b.timestamp                 -- R1 gửi trước R2 nhận
ORDER BY a.timestamp, b.timestamp;
