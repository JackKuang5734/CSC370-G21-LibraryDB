-- Implements fixes to satisfy ACID properties
-- Wraps multi-step library operations in transactions so they are all or nothing

USE csc370;

-- Atomicity/Durability: make the storage engine explicit (it is already the default).
ALTER TABLE ItemType ENGINE=InnoDB;
ALTER TABLE Location ENGINE=InnoDB;
ALTER TABLE Item ENGINE=InnoDB;
ALTER TABLE User ENGINE=InnoDB;
ALTER TABLE Loan ENGINE=InnoDB;
ALTER TABLE Hold ENGINE=InnoDB;
ALTER TABLE Genre ENGINE=InnoDB;
ALTER TABLE ItemGenre ENGINE=InnoDB;
ALTER TABLE ItemCollection ENGINE=InnoDB;
ALTER TABLE ItemTypeCollection ENGINE=InnoDB;

-- Consistency: let MySQL assign item ids so manual ids can't collide
DROP PROCEDURE IF EXISTS checkout_item;
DROP PROCEDURE IF EXISTS return_item;
DROP PROCEDURE IF EXISTS place_hold;
DROP PROCEDURE IF EXISTS mark_lost;
DROP PROCEDURE IF EXISTS mark_overdue;

DELIMITER //

-- Checkout: loan insert + item status + hold completion happen together or not at all
CREATE PROCEDURE checkout_item(IN p_item_id INT, IN p_user_id INT, IN p_days INT)
BEGIN
    DECLARE v_status VARCHAR(20) DEFAULT NULL;
    DECLARE v_type INT DEFAULT NULL;
    DECLARE v_loc INT DEFAULT NULL;
    DECLARE v_user_status VARCHAR(20) DEFAULT NULL;
    DECLARE v_ready INT DEFAULT 0;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    IF p_days IS NULL OR p_days < 1 THEN
        SET p_days = 21;
    END IF;

    START TRANSACTION;

    -- Isolation: lock the item row so a second checkout waits for this one.
    SELECT item_status, item_type_id, location_id
      INTO v_status, v_type, v_loc
      FROM Item WHERE item_id = p_item_id FOR UPDATE;

    IF v_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Item does not exist';
    END IF;

    SELECT user_status INTO v_user_status FROM User WHERE user_id = p_user_id;
    IF v_user_status IS NULL OR v_user_status <> 'Active' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'User does not exist or is not active';
    END IF;

    SELECT COUNT(*) INTO v_ready
      FROM Hold
     WHERE user_id = p_user_id AND item_type_id = v_type AND hold_status = 'ReadyForPickup'
       FOR UPDATE;

    IF v_status NOT IN ('Available', 'OnHold') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Item is not available for checkout';
    END IF;
    IF v_status = 'OnHold' AND v_ready = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Item is held for another user';
    END IF;

    INSERT INTO Loan (item_id, user_id, location_id, checkout_date, due_date, loan_status)
    VALUES (p_item_id, p_user_id, v_loc, CURDATE(), CURDATE() + INTERVAL p_days DAY, 'OnLoan');

    UPDATE Item SET item_status = 'OnLoan' WHERE item_id = p_item_id;

    UPDATE Hold SET hold_status = 'Completed'
     WHERE user_id = p_user_id AND item_type_id = v_type AND hold_status = 'ReadyForPickup'
     ORDER BY queue_number LIMIT 1;

    COMMIT;
END //

-- Return: close the loan, then either free the copy or give it to the next hold in line
CREATE PROCEDURE return_item(IN p_item_id INT)
BEGIN
    DECLARE v_type INT DEFAULT NULL;
    DECLARE v_loc INT DEFAULT NULL;
    DECLARE v_loan INT DEFAULT NULL;
    DECLARE v_hold INT DEFAULT NULL;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT item_type_id, location_id INTO v_type, v_loc
      FROM Item WHERE item_id = p_item_id FOR UPDATE;
    IF v_type IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Item does not exist';
    END IF;

    SELECT loan_id INTO v_loan
      FROM Loan
     WHERE item_id = p_item_id AND loan_status IN ('OnLoan', 'Overdue', 'Lost')
       FOR UPDATE;
    IF v_loan IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Item has no active loan';
    END IF;

    UPDATE Loan SET loan_status = 'Returned' WHERE loan_id = v_loan;

    -- Two simultaneous returns claim different waiting holds
    SELECT hold_id INTO v_hold
      FROM Hold
     WHERE item_type_id = v_type AND location_id = v_loc AND hold_status = 'Waiting'
     ORDER BY queue_number LIMIT 1
       FOR UPDATE SKIP LOCKED;

    IF v_hold IS NOT NULL THEN
        UPDATE Hold SET hold_status = 'ReadyForPickup' WHERE hold_id = v_hold;
        UPDATE Item SET item_status = 'OnHold' WHERE item_id = p_item_id;
    ELSE
        UPDATE Item SET item_status = 'Available' WHERE item_id = p_item_id;
    END IF;

    COMMIT;
END //

-- Place a hold: the queue number is computed and inserted in one locked transaction
CREATE PROCEDURE place_hold(IN p_user_id INT, IN p_item_type_id INT, IN p_location_id INT, IN p_days INT)
BEGIN
    DECLARE v_user_status VARCHAR(20) DEFAULT NULL;
    DECLARE v_next INT DEFAULT 1;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    IF p_days IS NULL OR p_days < 1 THEN
        SET p_days = 14;
    END IF;

    START TRANSACTION;

    SELECT user_status INTO v_user_status FROM User WHERE user_id = p_user_id;
    IF v_user_status IS NULL OR v_user_status <> 'Active' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'User does not exist or is not active';
    END IF;

    SELECT COALESCE(MAX(queue_number), 0) + 1 INTO v_next
      FROM Hold
     WHERE item_type_id = p_item_type_id AND location_id = p_location_id
       AND hold_status <> 'Completed'
       FOR UPDATE;

    INSERT INTO Hold (item_type_id, user_id, location_id, queue_number,
                      hold_created_date, hold_expiry_date, hold_status)
    VALUES (p_item_type_id, p_user_id, p_location_id, v_next,
            CURDATE(), CURDATE() + INTERVAL p_days DAY, 'Waiting');

    COMMIT;
END //

-- Lost: the loan and the physical item change status together
CREATE PROCEDURE mark_lost(IN p_loan_id INT)
BEGIN
    DECLARE v_item INT DEFAULT NULL;
    DECLARE v_status VARCHAR(20) DEFAULT NULL;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT item_id, loan_status INTO v_item, v_status
      FROM Loan WHERE loan_id = p_loan_id FOR UPDATE;
    IF v_item IS NULL OR v_status NOT IN ('OnLoan', 'Overdue') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Loan not found or not active';
    END IF;

    UPDATE Loan SET loan_status = 'Lost' WHERE loan_id = p_loan_id;
    UPDATE Item SET item_status = 'Lost' WHERE item_id = v_item;

    COMMIT;
END //

-- Overdue: a single statement, so already atomic. The item stays OnLoan
CREATE PROCEDURE mark_overdue()
BEGIN
    UPDATE Loan SET loan_status = 'Overdue'
     WHERE loan_status = 'OnLoan' AND due_date < CURDATE();
END //

DELIMITER ;


