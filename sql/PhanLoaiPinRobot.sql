-- 1.lấy ra robot pin dưới 50
USE baitaplon;
SELECT Name,BatteryLevel FROM Robots
WHERE BatteryLevel < 50;

-- 2.Lấy danh sách nhiệm vụ có Priority='High' và Duration > 30
SELECT TaskName,Priority,Duration FROM tasks
WHERE Priority = 'HIGH' and  Duration > 30;

USE baitaplon;
-- Hiển thị bảng gồm Robot Name, TaskName, Algorithm Name, Sensor Value
SELECT r.Name AS Name,
       t.TaskName,
       a.Name AS AlgorithmID,
       s.Value AS value
FROM Robots r
JOIN Tasks t ON r.RobotID = t.RobotID
JOIN Algorithms a ON t.TaskID = a.TaskID
JOIN Sensors s ON r.RobotID = s.RobotID;

-- Hiên thị trạng thái Working
SELECT r.Name AS Name,
       t.TaskName,
       l.Timestamp,
       l.Event,
       l.Status
FROM Robots r
JOIN Tasks t ON r.RobotID = t.RobotID
JOIN RobotLogs l ON r.RobotID = l.RobotID
WHERE l.Status = 'Working';



