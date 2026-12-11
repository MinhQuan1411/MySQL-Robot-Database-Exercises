CREATE TABLE RobotCommand (
  cmd_id       INT AUTO_INCREMENT PRIMARY KEY,
  sender_id    VARCHAR(10)  NOT NULL,
  receiver_id  VARCHAR(10)  NOT NULL,
  cmd_content  VARCHAR(255) NOT NULL,
  timestamp    DATETIME     NOT NULL,

  FOREIGN KEY (sender_id) REFERENCES Robot(robot_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  FOREIGN KEY (receiver_id) REFERENCES Robot(robot_id)
    ON UPDATE CASCADE ON DELETE CASCADE
);

-- Tăng tốc các truy vấn lọc theo người gửi/nhận và ngày
CREATE INDEX idx_cmd_sender_receiver_ts
  ON RobotCommand(sender_id, receiver_id, timestamp);

-- them du lieu mẫu
INSERT INTO RobotCommand (sender_id, receiver_id, cmd_content, timestamp) VALUES
('R1', 'R2', 'Move to A', '2025-09-01 08:00:00'),
('R2', 'R1', 'OK',        '2025-09-01 08:01:00');
