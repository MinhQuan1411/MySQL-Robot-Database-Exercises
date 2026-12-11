SELECT cmd_id, sender_id, receiver_id, cmd_content, timestamp
FROM RobotCommand
WHERE sender_id = 'R1'
  AND receiver_id = 'R2'
  AND DATE(timestamp) = '2025-09-01'
ORDER BY timestamp;
