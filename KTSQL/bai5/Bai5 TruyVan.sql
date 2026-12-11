-- (1) Tính thời gian trung bình 1 task của từng robot
SELECT 
    robot_id,
    AVG(TIMESTAMPDIFF(MINUTE, start_time, end_time)) AS avg_task_time_min
FROM Performance
GROUP BY robot_id;

-- (2) Tìm robot có hiệu suất cao nhất 
-- (hiệu suất cao nhất = thời gian trung bình 1 task thấp nhất)
SELECT 
    robot_id,
    AVG(TIMESTAMPDIFF(MINUTE, start_time, end_time)) AS avg_task_time_min
FROM Performance
GROUP BY robot_id
ORDER BY avg_task_time_min ASC
LIMIT 1;
