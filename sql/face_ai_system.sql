-- =========================================
-- RESET DATABASE (QUAN TRỌNG)
-- =========================================
DROP DATABASE IF EXISTS face_ai_system;
CREATE DATABASE face_ai_system;
USE face_ai_system;

-- =========================================
-- BẢNG NGƯỜI
-- =========================================
CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    class VARCHAR(50) NOT NULL,
    mssv VARCHAR(20) UNIQUE NOT NULL
);

-- =========================================
-- BẢNG ẢNH + ENCODING
-- =========================================
CREATE TABLE face_data (
    face_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    image_path VARCHAR(255) NOT NULL,
    face_encoding LONGTEXT NOT NULL,

    FOREIGN KEY (student_id) REFERENCES students(id)
    ON DELETE CASCADE
);

-- =========================================
-- BẢNG CHO LABVIEW (QUAN TRỌNG NHẤT)
-- =========================================
CREATE TABLE system_status (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    class VARCHAR(50),
    mssv VARCHAR(20),
    status VARCHAR(10),
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- =========================================
-- KHỞI TẠO TRẠNG THÁI BAN ĐẦU
-- =========================================
INSERT INTO system_status (id, name, class, mssv, status)
VALUES (1, 'UNKNOWN', 'UNKNOWN', 'UNKNOWN', 'FAIL');

-- =========================================
-- DỮ LIỆU MẪU
-- =========================================
INSERT INTO students (name, class, mssv)
VALUES ('Nguyen Van A', 'LOP01', 'SV0001');

-- =========================================
-- THÊM ẢNH
-- =========================================
INSERT INTO face_data (student_id, image_path, face_encoding)
VALUES
(1, 'faces/person1.jpg', '0.123,0.456,0.789,...');

-- =========================================
-- VIEW CHO LABVIEW
-- =========================================
CREATE VIEW view_labview AS
SELECT 
    name,
    class,
    mssv,
    status
FROM system_status
WHERE id = 1;

-- =========================================
-- PROCEDURE UPDATE (PYTHON GỌI)
-- =========================================
DELIMITER $$

CREATE PROCEDURE update_system(
    IN p_name VARCHAR(100),
    IN p_class VARCHAR(50),
    IN p_mssv VARCHAR(20),
    IN p_status VARCHAR(10)
)
BEGIN
    UPDATE system_status
    SET 
        name = p_name,
        class = p_class,
        mssv = p_mssv,
        status = p_status,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = 1;
END $$

DELIMITER ;

-- =========================================
-- TEST
-- =========================================
CALL update_system('Nguyen Van A', 'LOP01', 'SV0001', 'OK');

-- =========================================
-- KIỂM TRA
-- =========================================
SELECT * FROM view_labview;
UPDATE face_data
SET image_path = 'faces/person1.jpg'
WHERE face_id = 1;