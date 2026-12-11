USE ROBOT_ROUTE_DB;

INSERT INTO Robot (robot_id, robot_name)
SELECT x.robot_id, MIN(x.robot_name) AS robot_name
FROM RobotRoute x
JOIN (
  SELECT robot_id, MAX(timestamp) AS max_ts
  FROM RobotRoute
  GROUP BY robot_id
) t ON t.robot_id = x.robot_id AND t.max_ts = x.timestamp
GROUP BY x.robot_id
ON DUPLICATE KEY UPDATE robot_name = VALUES(robot_name);

INSERT IGNORE INTO Operator(name)
SELECT DISTINCT operator
FROM RobotRoute
WHERE operator IS NOT NULL AND operator <> '';

INSERT INTO RouteLog (robot_id, op_id, location, timestamp)
SELECT rr.robot_id, o.op_id, rr.location, rr.timestamp
FROM RobotRoute rr
JOIN Operator o ON o.name = rr.operator;


