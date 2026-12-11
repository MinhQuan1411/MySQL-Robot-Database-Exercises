/* =======================================================
   1) Tạo database
   ======================================================= */
DROP DATABASE IF EXISTS FRUIT;
CREATE DATABASE FRUIT
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE FRUIT;

/* =======================================================
   2) Tạo bảng Fruit
   ======================================================= */
CREATE TABLE Fruit (
    FruitID VARCHAR(10) NOT NULL PRIMARY KEY,    -- Khóa chính, tự tăng
    CommonName VARCHAR(100) NOT NULL,          -- Tên thường gọi (Ví dụ: Táo)
    ScientificName VARCHAR(150),               -- Tên khoa học (Ví dụ: Malus domestica)
    Color VARCHAR(50),                          -- Màu (Ví dụ: Red, Yellow)
    Taste VARCHAR(50)                           -- Vị (Ví dụ: Sweet, Sour)
) ENGINE=InnoDB;
