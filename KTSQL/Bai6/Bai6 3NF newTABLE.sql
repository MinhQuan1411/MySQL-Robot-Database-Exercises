USE ROBOT_ROUTE_DB;
-- Robot
CREATE TABLE Robot (
  robot_id   VARCHAR(10) PRIMARY KEY,
  robot_name VARCHAR(100) NOT NULL
);

-- Operator
CREATE TABLE Operator (
  op_id INT AUTO_INCREMENT PRIMARY KEY,
  name  VARCHAR(100) NOT NULL
  -- Nếu chắc chắn tên duy nhất thì bật:
  -- , UNIQUE KEY uq_operator_name (name)
);

-- RouteLog
CREATE TABLE RouteLog (
  log_id    BIGINT AUTO_INCREMENT PRIMARY KEY,
  robot_id  VARCHAR(10) NOT NULL,
  op_id     INT NOT NULL,
  location  VARCHAR(100) NOT NULL,
  timestamp DATETIME NOT NULL,
  CONSTRAINT fk_rl_robot FOREIGN KEY (robot_id) REFERENCES Robot(robot_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_rl_op FOREIGN KEY (op_id) REFERENCES Operator(op_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  UNIQUE KEY uq_robot_time (robot_id, timestamp),          -- chặn ghi trùng (tuỳ nghiệp vụ)
  KEY idx_rl_robot_ts (robot_id, timestamp),
  KEY idx_rl_op_ts (op_id, timestamp)
);
