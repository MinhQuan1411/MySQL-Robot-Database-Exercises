CREATE TABLE RobotCommand (
    cmd_id INT PRIMARY KEY AUTO_INCREMENT,       -- 🔹 KHÓA CHÍNH: Mã lệnh duy nhất
    sender_id VARCHAR(10),                       -- 🔸 KHÓA NGOẠI: Robot gửi lệnh
    receiver_id VARCHAR(10),                     -- 🔸 KHÓA NGOẠI: Robot nhận lệnh
    cmd_content VARCHAR(255),                    -- Nội dung lệnh
    timestamp DATETIME,                          -- Thời điểm gửi lệnh
    FOREIGN KEY (sender_id) REFERENCES Robot(robot_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES Robot(robot_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

INSERT INTO RobotCommand (sender_id, receiver_id, cmd_content, timestamp) VALUES
('R1', 'R2', 'Move to A', '2025-09-01 08:00:00'),
('R2', 'R1', 'OK', '2025-09-01 08:01:00');

SELECT *
FROM RobotCommand
WHERE sender_id = 'R1'
  AND receiver_id = 'R2'
  AND DATE(timestamp) = '2025-09-01';

