CREATE DATABASE IF NOT EXISTS Robot;
USE Robot;

DROP TABLE IF EXISTS Robots;

CREATE TABLE Robots (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    type VARCHAR(50),
    `year` INT
);

INSERT INTO Robots (name, type, `year`) VALUES
('Alpha', 'wheeled', 2022),
('Beta',  'drone',   2023),
('Gamma', 'arm',     2021),
('Delta', 'drone',   2023);

-- câu 1a: chọn robot từ loại drone

SELECT * FROM Robots WHERE type ='drone';

-- Câu 1b : chọn robot từ năm
SELECT * FROM Robots WHERE year >2021;
-- CHọn cột mong muốn 
SELECT name,type FROM Robots;

CREATE TABLE Sensors (
	sid INT PRIMARY KEY,
    robot_id INT PRIMARY KEY,
    type VARCHAR(50)
);
INSERT INTO Sensors (sid,robot_id,type) VALUES
('101','1','temp'),
('102','2','lidar');

SELECT * FROM Robots,Sensors;

