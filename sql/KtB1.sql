CREATE DATABASE IF NOT EXISTS Robot_KT_B1;
-- Robot
DROP TABLE IF EXISTS Robot;
CREATE TABLE Robot (
    robot_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50),
    year YEAR
);

-- Sensor
DROP TABLE IF EXISTS Sensor;
CREATE TABLE Sensor (
    sensor_id INT PRIMARY KEY AUTO_INCREMENT,
    type VARCHAR(50) NOT NULL,
    robot_id INT,
    value FLOAT,
    timestamp DATETIME,
    FOREIGN KEY (robot_id) REFERENCES Robot(robot_id)
);

-- Operator
DROP TABLE IF EXISTS Operator;
CREATE TABLE Operator (
    op_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    shift VARCHAR(20)
);

-- DataLog
DROP TABLE IF EXISTS DataLog;
CREATE TABLE DataLog (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    robot_id INT,
    sensor_id INT,
    timestamp DATETIME NOT NULL,
    value FLOAT,
    FOREIGN KEY (robot_id) REFERENCES Robot(robot_id),
    FOREIGN KEY (sensor_id) REFERENCES Sensor(sensor_id)
    -- Nếu muốn quản lý ai nhập log, có thể thêm:
    -- op_id INT,
    -- FOREIGN KEY (op_id) REFERENCES Operator(op_id)
);
