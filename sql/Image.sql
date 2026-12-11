CREATE DATABASE IF NOT EXISTS hinh_anh;
USE hinh_anh;
DROP TABLE IF EXISTS image;
CREATE TABLE image (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    Image_name VARCHAR(225),
    Image_data LONGBLOB,
    Description TEXT
);

INSERT INTO image (Image_name, Image_data, Description)
VALUES 
('Chó Alaska',
 LOAD_FILE(''),
 'Alaska'),
('Chó Pitbull',
 LOAD_FILE(''),
 'Pitbull');

SELECT ID, Image_name, Image_data, Description FROM image;
