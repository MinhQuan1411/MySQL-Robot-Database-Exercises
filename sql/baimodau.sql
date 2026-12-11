CREATE DATABASE bai2
GO
-- sử dụng bảng 
USE bai2
GO
CREATE TABLE GiaoVien
	(
	MsGv NVARCHAR(10),
	ten NVARCHAR (100)
	)
	
-- sửa bản , thêm cột ngày sinh
ALTER TABLE GiaoVien ADD NgaySinh DATE 

-- xóa toàn bộ dữ liệu của bảng 
TRUNCATE TABLE GiaoVien
	