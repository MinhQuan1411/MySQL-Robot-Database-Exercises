-- 1️XÓA DATABASE CŨ (NẾU CÓ) VÀ TẠO MỚI
-- ==============================================
DROP DATABASE IF EXISTS ROBOT_ROUTE_DB;
CREATE DATABASE ROBOT_ROUTE_DB;
USE ROBOT_ROUTE_DB;

-- ==============================================
-- 2️TẠO BẢNG RobotRoute
-- ==============================================
CREATE TABLE RobotRoute (
    route_id INT AUTO_INCREMENT PRIMARY KEY,   -- ID duy nhất cho mỗi bản ghi
    robot_id VARCHAR(10) NOT NULL,             -- Mã robot (VD: R1, R2)
    robot_name VARCHAR(100) NOT NULL,          -- Tên robot (VD: AlphaBot)
    location VARCHAR(100) NOT NULL,            -- Khu vực (VD: Zone_A, Zone_B)
    operator VARCHAR(100) NOT NULL,            -- Tên người điều khiển
    timestamp DATETIME NOT NULL                -- Thời điểm ghi nhận
);