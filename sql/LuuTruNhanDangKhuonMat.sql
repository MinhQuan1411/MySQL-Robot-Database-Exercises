-- =========================
-- 1. Tạo database
-- =========================
CREATE DATABASE IF NOT EXISTS FACE_RECOGNITION;
USE FACE_RECOGNITION;

-- =========================
-- 2. Xóa bảng cũ
-- =========================
DROP TABLE IF EXISTS FaceLog;
DROP TABLE IF EXISTS Operator;

-- =========================
-- 3. Bảng Operator
-- =========================
CREATE TABLE Operator (
    op_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    birth_date DATE,
    hometown VARCHAR(150),
    job VARCHAR(100),
    address VARCHAR(200),
    image_path VARCHAR(255)
);

-- =========================
-- 4. Bảng FaceLog
-- =========================
CREATE TABLE FaceLog (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    op_id INT,
    detected_time DATETIME NOT NULL,
    confidence FLOAT,
    FOREIGN KEY (op_id) REFERENCES Operator(op_id)
        ON DELETE SET NULL ON UPDATE CASCADE
);

-- =========================
-- 5. Thêm dữ liệu mẫu
-- =========================
-- =========================
-- 5. Thêm dữ liệu mẫu
-- =========================
INSERT INTO Operator (name, birth_date, hometown, job, address, image_path)
VALUES
('Nguyen Van A', '2000-01-01', 'Hà Nội', 'Kỹ sư AI', 'Quận 1, TP.HCM', 'faces/person1.jpg'),
('Tran Thi B', '2000-02-02', 'Đà Nẵng', 'Kỹ sư AI', 'Quận 3, TP.HCM', 'faces/person2.jpg'),
('Le Van C', '2000-03-03', 'Cần Thơ', 'Kỹ sư AI', 'Quận 5, TP.HCM', 'faces/person3.jpg'),
('Pham Thi D', '2000-04-04', 'Huế', 'Kỹ sư AI', 'Quận 7, TP.HCM', 'faces/person4.jpg'),
('Hoang Van E', '2000-05-05', 'Hải Phòng', 'Kỹ sư AI', 'Quận 10, TP.HCM', 'faces/person5.jpg');

