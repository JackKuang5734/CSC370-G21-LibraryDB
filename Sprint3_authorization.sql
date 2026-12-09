USE csc370;

CREATE USER IF NOT EXISTS 'user'@'localhost' IDENTIFIED BY RANDOM PASSWORD, 'staff'@'localhost' IDENTIFIED BY RANDOM PASSWORD;

CREATE OR REPLACE SQL SECURITY DEFINER VIEW catalogue AS
SELECT item_title, item_author, item_type
FROM ItemType;

GRANT SELECT ON csc370.catalogue TO 'user'@'localhost';
GRANT SELECT ON csc370.* TO 'staff'@'localhost';

GRANT EXECUTE ON PROCEDURE csc370.checkout_item TO 'staff'@'localhost';
GRANT EXECUTE ON PROCEDURE csc370.return_item TO 'staff'@'localhost';
GRANT EXECUTE ON PROCEDURE csc370.place_hold TO 'staff'@'localhost';
GRANT EXECUTE ON PROCEDURE csc370.mark_lost TO 'staff'@'localhost';
GRANT EXECUTE ON PROCEDURE csc370.mark_overdue TO 'staff'@'localhost';

SHOW GRANTS FOR 'user'@'localhost';
SHOW GRANTS FOR 'staff'@'localhost';
