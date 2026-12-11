-- Tạo bản
CREATE TABLE RobotRoute (
  robot_id    VARCHAR(10),
  robot_name  VARCHAR(100),
  location    VARCHAR(100),
  operator    VARCHAR(100),
  timestamp   DATETIME,
  PRIMARY KEY (robot_id, timestamp)
);

-- Thêm dữ liệu mẫu
-- INSERT INTO RobotRoute (robot_id, robot_name, location, operator, timestamp) VALUES
-- ('R1', 'AlphaBot', 'Zone A', 'Nguyen Van A', '2025-09-01 08:00:00'),
-- ('R1', 'AlphaBot', 'Zone B', 'Nguyen Van A', '2025-09-01 08:10:00'),
-- ('R1', 'AlphaBot', 'Zone D', 'Nguyen Van A', '2025-09-01 09:00:00'),
-- ('R2', 'BetaBot',  'Zone C', 'Tran Thi B',   '2025-09-01 08:05:00'),
-- ('R2', 'BetaBot',  'Zone A', 'Tran Thi B',   '2025-09-01 09:15:00'),
-- ('R3', 'GammaBot', 'Zone E', 'Le Hoang C',   '2025-09-01 10:00:00'),
-- ('R3', 'GammaBot', 'Dock',   'Le Hoang C',   '2025-09-01 11:30:00');