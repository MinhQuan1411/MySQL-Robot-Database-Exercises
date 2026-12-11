-- ====================================================
-- 2️TẠO CÁC BẢNG
-- ====================================================

-- Bảng Robot
CREATE TABLE Robot (
    robot_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50),
    year INT
);

-- Bảng Sensor
CREATE TABLE Sensor (
    sensor_id VARCHAR(10) PRIMARY KEY,
    type VARCHAR(50),
    robot_id VARCHAR(10),
    value VARCHAR(50),
    timestamp DATETIME,
    FOREIGN KEY (robot_id) REFERENCES Robot(robot_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

-- Bảng Operator
CREATE TABLE Operator (
    op_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100),
    shift VARCHAR(50)
);

-- Bảng DataLog
CREATE TABLE DataLog (
    log_id VARCHAR(10) PRIMARY KEY,
    robot_id VARCHAR(10),
    sensor_id VARCHAR(10),
    timestamp DATETIME,
    value VARCHAR(50),
    FOREIGN KEY (robot_id) REFERENCES Robot(robot_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (sensor_id) REFERENCES Sensor(sensor_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);


-- ====================================================
-- 3️THÊM DỮ LIỆU MẪU
-- ====================================================

-- Dữ liệu Robot
INSERT INTO Robot (robot_id, name, type, year) VALUES
('R1', 'AlphaBot', 'AGV', 2023),
('R2', 'BetaBot', 'Drone', 2024),
('R3', 'GammaBot', 'Arm', 2025);

-- Dữ liệu Sensor
INSERT INTO Sensor (sensor_id, type, robot_id, value, timestamp) VALUES
('S1', 'Temp', 'R1', '28.5', '2025-09-01 08:00:00'),
('S2', 'Camera', 'R2', 'N/A', '2025-09-01 08:05:00'),
('S3', 'Lidar', 'R3', '15.7', '2025-09-01 08:10:00'),
('S4', 'Pressure', 'R1', '101.3', '2025-09-01 08:15:00');

-- Dữ liệu Operator (không dấu)
INSERT INTO Operator (op_id, name, shift) VALUES
('O1', 'Minh Quan', 'Ca sang'),
('O2', 'An Vu Thanh', 'Ca chieu'),
('O3', 'An Trieu', 'Ca dem');

-- Dữ liệu DataLog
INSERT INTO DataLog (log_id, robot_id, sensor_id, timestamp, value) VALUES
('L1', 'R1', 'S1', '2025-09-01 08:00:00', '28.5'),
('L2', 'R1', 'S4', '2025-09-01 08:20:00', '101.3'),
('L3', 'R2', 'S2', '2025-09-01 08:25:00', 'N/A'),
('L4', 'R3', 'S3', '2025-09-01 08:30:00', '15.7'),
('L5', 'R1', 'S1', '2025-09-01 08:35:00', '29.0');
