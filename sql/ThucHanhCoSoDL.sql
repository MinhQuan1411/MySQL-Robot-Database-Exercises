-- Tạo database
DROP DATABASE IF EXISTS DoanhNghiepRobot;
CREATE DATABASE DoanhNghiepRobot;
USE DoanhNghiepRobot;

-- Bảng Robot
CREATE TABLE Robot (
    MaRobot VARCHAR(10) PRIMARY KEY,
    TenRobot VARCHAR(50) NOT NULL,
    Loai VARCHAR(50)
);

-- Bảng DuAn
CREATE TABLE DuAn (
    MaDA VARCHAR(10) PRIMARY KEY,
    TenDuAn VARCHAR(100),
    ThoiHan DATE
);

-- Bảng ThamGia (quan hệ N–M)
CREATE TABLE ThamGia (
    MaRobot VARCHAR(10),
    MaDA VARCHAR(10),
    VaiTro VARCHAR(50),
    PRIMARY KEY (MaRobot, MaDA),
    FOREIGN KEY (MaRobot) REFERENCES Robot(MaRobot),
    FOREIGN KEY (MaDA) REFERENCES DuAn(MaDA)
);

-- Dữ liệu mẫu
INSERT INTO Robot VALUES 
('R1','Robot A','Di chuyển'),
('R2','Robot B','Gắp'),
('R3','Robot C','Kiểm tra');

INSERT INTO DuAn VALUES
('DA1','Vận chuyển tự động','2025-09-30'),
('DA2','Lắp ráp thông minh','2025-10-15');

INSERT INTO ThamGia VALUES
('R1','DA1','Chủ lực'),
('R2','DA1','Hỗ trợ'),
('R3','DA1','Hỗ trợ'),
('R1','DA2','Hỗ trợ'),
('R2','DA2','Chủ lực');

-- Truy vấn 1: Liệt kê robot tham gia dự án "Vận chuyển tự động"
SELECT r.TenRobot, r.Loai, tg.VaiTro
FROM Robot r
JOIN ThamGia tg ON r.MaRobot = tg.MaRobot
JOIN DuAn da ON tg.MaDA = da.MaDA
WHERE da.TenDuAn = 'Vận chuyển tự động';

-- Truy vấn 2: Dự án có nhiều robot tham gia nhất
SELECT da.TenDuAn, COUNT(tg.MaRobot) AS SoRobot
FROM DuAn da
JOIN ThamGia tg ON da.MaDA = tg.MaDA
GROUP BY da.MaDA
ORDER BY SoRobot DESC
LIMIT 1;

-- Truy vấn 3: Robot tham gia đồng thời cả 2 dự án
SELECT r.TenRobot
FROM Robot r
JOIN ThamGia tg1 ON r.MaRobot = tg1.MaRobot
JOIN ThamGia tg2 ON r.MaRobot = tg2.MaRobot
WHERE tg1.MaDA='DA1' AND tg2.MaDA='DA2';
