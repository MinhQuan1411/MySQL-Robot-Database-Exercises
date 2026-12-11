USE ROBOT_SYSTEM;

ALTER TABLE ImageData
  ADD COLUMN mime_type  VARCHAR(50)      NULL AFTER img_path,
  ADD COLUMN image_blob LONGBLOB         NULL AFTER mime_type,
  ADD COLUMN file_size  INT UNSIGNED     NULL AFTER image_blob;
