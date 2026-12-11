-- ==============================================
-- DATABASE: hospital_robot_system
-- Hệ thống Robot y tế vận chuyển thuốc
-- ==============================================

DROP DATABASE IF EXISTS hospital_robot_system;
CREATE DATABASE hospital_robot_system;
USE hospital_robot_system;

-- ==============================================
-- 1️⃣ BẢNG BỆNH NHÂN (thêm thủ công từ Python)
-- ==============================================
CREATE TABLE Patients (
    patient_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    address VARCHAR(200),
    birth_year INT,
    room_number VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==============================================
-- 2️⃣ BẢNG THUỐC (10 loại thuốc có sẵn)
-- ==============================================
CREATE TABLE Medicines (
    medicine_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    unit VARCHAR(20),
    stock_qty INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO Medicines (name, description, unit, stock_qty) VALUES
('Paracetamol', 'Giảm đau, hạ sốt thông thường', 'viên', 500),
('Amoxicillin', 'Kháng sinh phổ rộng', 'viên', 300),
('Vitamin C', 'Tăng sức đề kháng, chống oxy hóa', 'viên', 200),
('Ibuprofen', 'Giảm đau, kháng viêm', 'viên', 400),
('Cefalexin', 'Kháng sinh nhóm Cephalosporin', 'viên', 250),
('Omeprazole', 'Giảm tiết acid dạ dày', 'viên', 350),
('Loperamide', 'Điều trị tiêu chảy', 'viên', 150),
('Cetirizine', 'Chống dị ứng, hắt hơi, sổ mũi', 'viên', 500),
('Aspirin', 'Giảm đau, hạ sốt, chống viêm', 'viên', 300),
('Salbutamol', 'Giãn phế quản, điều trị hen suyễn', 'viên', 200);

-- ==============================================
-- 3️⃣ BẢNG ROBOT
-- ==============================================
CREATE TABLE Robots (
    robot_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    model VARCHAR(50),
    status ENUM('idle', 'delivering', 'maintenance') DEFAULT 'idle',
    last_active TIMESTAMP NULL
);

INSERT INTO Robots (name, model, status) VALUES
('Robot-A', 'RX-200', 'idle'),
('Robot-B', 'RX-300', 'idle'),
('Robot-C', 'RX-500', 'idle');

-- ==============================================
-- 4️⃣ BẢNG ĐƠN THUỐC (Prescription)
-- ==============================================
CREATE TABLE Prescriptions (
    prescription_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    prescriber VARCHAR(100),
    status ENUM('pending', 'preparing', 'delivering', 'delivered', 'cancelled') DEFAULT 'pending',
    total_items INT DEFAULT 0,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE
);

-- ==============================================
-- 5️⃣ CHI TIẾT ĐƠN THUỐC
-- ==============================================
CREATE TABLE PrescriptionItems (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    prescription_id INT NOT NULL,
    medicine_id INT NOT NULL,
    quantity INT NOT NULL,
    dose VARCHAR(100),
    notes TEXT,
    FOREIGN KEY (prescription_id) REFERENCES Prescriptions(prescription_id) ON DELETE CASCADE,
    FOREIGN KEY (medicine_id) REFERENCES Medicines(medicine_id)
);

-- ==============================================
-- 6️⃣ LỊCH SỬ VẬN CHUYỂN
-- ==============================================
CREATE TABLE TransportLogs (
    transport_id INT AUTO_INCREMENT PRIMARY KEY,
    prescription_id INT NOT NULL,
    robot_id INT NOT NULL,
    status ENUM('assigned', 'in_progress', 'completed', 'failed') DEFAULT 'assigned',
    started_at TIMESTAMP NULL,
    finished_at TIMESTAMP NULL,
    assigned_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (prescription_id) REFERENCES Prescriptions(prescription_id) ON DELETE CASCADE,
    FOREIGN KEY (robot_id) REFERENCES Robots(robot_id)
);

-- ==============================================
-- 7️⃣ PROCEDURE: PHÂN CÔNG GIAO ĐƠN THUỐC
-- ==============================================
DELIMITER //
CREATE PROCEDURE assignTransport(
    IN pres_id INT,
    IN rob_id INT,
    IN assigned_by_name VARCHAR(100)
)
BEGIN
    DECLARE pres_status VARCHAR(20);
    DECLARE rob_status VARCHAR(20);

    -- Kiểm tra trạng thái đơn thuốc
    SELECT status INTO pres_status FROM Prescriptions WHERE prescription_id = pres_id;
    IF pres_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '❌ Không tìm thấy đơn thuốc!';
    END IF;

    -- Kiểm tra trạng thái robot
    SELECT status INTO rob_status FROM Robots WHERE robot_id = rob_id;
    IF rob_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '❌ Không tìm thấy robot!';
    END IF;

    IF rob_status != 'idle' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '⚠️ Robot đang bận!';
    END IF;

    -- Cập nhật trạng thái robot và đơn thuốc
    UPDATE Robots SET status='delivering', last_active=NOW() WHERE robot_id = rob_id;
    UPDATE Prescriptions SET status='delivering' WHERE prescription_id = pres_id;

    -- Ghi log vận chuyển
    INSERT INTO TransportLogs (prescription_id, robot_id, status, started_at, assigned_by)
    VALUES (pres_id, rob_id, 'in_progress', NOW(), assigned_by_name);
END //
DELIMITER ;

-- ==============================================
-- 8️⃣ PROCEDURE: HOÀN THÀNH GIAO THUỐC
-- ==============================================
DELIMITER //
CREATE PROCEDURE completeTransport(
    IN pres_id INT,
    IN rob_id INT
)
BEGIN
    UPDATE TransportLogs 
        SET status='completed', finished_at=NOW() 
        WHERE prescription_id=pres_id AND robot_id=rob_id AND status='in_progress';

    UPDATE Robots SET status='idle', last_active=NOW() WHERE robot_id=rob_id;
    UPDATE Prescriptions SET status='delivered' WHERE prescription_id=pres_id;
END //
DELIMITER ;

-- ==============================================
-- 9️⃣ VIEW: LỊCH SỬ GIAO THUỐC (để pandas đọc được)
-- ==============================================
CREATE OR REPLACE VIEW v_transport_history AS
SELECT 
    t.transport_id,
    r.name AS robot_name,
    p.full_name AS patient_name,
    pr.prescriber AS doctor_name,
    pr.notes AS prescription_note,
    t.started_at,
    t.finished_at,
    t.status
FROM TransportLogs t
JOIN Robots r ON t.robot_id = r.robot_id
JOIN Prescriptions pr ON t.prescription_id = pr.prescription_id
JOIN Patients p ON pr.patient_id = p.patient_id
ORDER BY t.started_at DESC;
ALTER TABLE Patients ADD COLUMN birth_date DATE NULL;
