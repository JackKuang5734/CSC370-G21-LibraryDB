-- CSC 370 Sprint 3 trigger tests
-- Run Sprint3_add_triggers.sql first.
-- Run this in a fresh MySQL session with no open transaction:
--   USE csc370;
--   SOURCE C:/full/path/Sprint3_trigger_tests.sql;
--
-- Test fixtures are created inside a transaction and rolled back at the end.
-- Test results are kept in a TEMPORARY MEMORY table so they remain visible
-- after the fixture transaction is rolled back.
-- Requires MySQL 5.7+ (GET STACKED DIAGNOSTICS is used to distinguish
-- trigger SIGNALs from unrelated SQL errors).

USE csc370;

SELECT 'Sprint 3 trigger tests: starting' AS progress;

DROP TEMPORARY TABLE IF EXISTS sprint3_trigger_test_results;
CREATE TEMPORARY TABLE sprint3_trigger_test_results (
    test_name    VARCHAR(140) NOT NULL,
    expected     VARCHAR(10)  NOT NULL,
    actual       VARCHAR(10)  NOT NULL,
    result       VARCHAR(10)  NOT NULL,
    details      VARCHAR(255) NULL
) ENGINE = MEMORY;

-- This helper runs one UPDATE in a savepoint. A trigger SIGNAL SQLSTATE 45000
-- counts as REJECT; any other SQL error is reported as ERROR, not a false PASS.
DROP PROCEDURE IF EXISTS Sprint3RunTriggerTest;
DELIMITER //
CREATE PROCEDURE Sprint3RunTriggerTest(
    IN p_test_name VARCHAR(140),
    IN p_sql TEXT,
    IN p_expected VARCHAR(10)
)
BEGIN
    DECLARE v_error TINYINT DEFAULT 0;
    DECLARE v_prepared TINYINT DEFAULT 0;
    DECLARE v_sqlstate CHAR(5) DEFAULT '00000';
    DECLARE v_condition_count INT DEFAULT 0;
    DECLARE v_errno INT DEFAULT 0;
    DECLARE v_message TEXT DEFAULT NULL;
    DECLARE v_actual VARCHAR(10);

    SET @s3_test_sql = p_sql;
    SAVEPOINT s3_one_test;

    BEGIN
        DECLARE CONTINUE HANDLER FOR SQLEXCEPTION
        BEGIN
            SET v_error = 1;
            -- SET above can clear the handler's current diagnostics area.
            -- Read the original statement's error from the stacked area instead.
            GET STACKED DIAGNOSTICS v_condition_count = NUMBER;
            IF v_condition_count > 0 THEN
                GET STACKED DIAGNOSTICS CONDITION v_condition_count
                    v_sqlstate = RETURNED_SQLSTATE,
                    v_errno = MYSQL_ERRNO,
                    v_message = MESSAGE_TEXT;
            END IF;
        END;

        PREPARE s3_test_stmt FROM @s3_test_sql;
        IF v_error = 0 THEN
            SET v_prepared = 1;
            EXECUTE s3_test_stmt;
        END IF;
    END;

    IF v_prepared = 1 THEN
        DEALLOCATE PREPARE s3_test_stmt;
    END IF;

    -- Restore fixture state after both accepted and rejected UPDATE attempts.
    ROLLBACK TO SAVEPOINT s3_one_test;
    RELEASE SAVEPOINT s3_one_test;

    SET v_actual = CASE
        WHEN v_error = 0 THEN 'ACCEPT'
        WHEN v_sqlstate = '45000' THEN 'REJECT'
        ELSE 'ERROR'
    END;

    INSERT INTO sprint3_trigger_test_results
        (test_name, expected, actual, result, details)
    VALUES
        (p_test_name,
         p_expected,
         v_actual,
         IF(v_actual = p_expected, 'PASS', 'FAIL'),
         IF(v_error = 1,
            CONCAT('SQLSTATE ', v_sqlstate, ', errno ', v_errno, ': ', COALESCE(v_message, '')),
            NULL));
END//
DELIMITER ;

-- Create uniquely named, disposable fixtures. A pair of test locations is
-- created so the immutable-location test always compares different IDs.
START TRANSACTION;

SET @s3_tag = REPLACE(UUID(), '-', '');
SET @s3_queue_first = (SELECT COALESCE(MAX(queue_number), 0) + 1 FROM Hold);
SET @s3_item_first = (SELECT COALESCE(MAX(item_id), 0) + 1 FROM Item);

INSERT INTO Location (location_name, address)
VALUES (CONCAT('Sprint 3 test location A ', @s3_tag),
        CONCAT('Temporary test address A ', @s3_tag));
SET @s3_loc1 = LAST_INSERT_ID();

INSERT INTO Location (location_name, address)
VALUES (CONCAT('Sprint 3 test location B ', @s3_tag),
        CONCAT('Temporary test address B ', @s3_tag));
SET @s3_loc2 = LAST_INSERT_ID();

INSERT INTO `User` (user_name, user_email, user_status)
VALUES (CONCAT('Sprint 3 test user A ', @s3_tag),
        CONCAT('s3-a-', @s3_tag, '@example.invalid'), 'Active');
SET @s3_user1 = LAST_INSERT_ID();

INSERT INTO `User` (user_name, user_email, user_status)
VALUES (CONCAT('Sprint 3 test user B ', @s3_tag),
        CONCAT('s3-b-', @s3_tag, '@example.invalid'), 'Active');
SET @s3_user2 = LAST_INSERT_ID();

INSERT INTO ItemType (item_title, item_author, item_publisher, item_type, item_release_date)
VALUES (CONCAT('Sprint 3 test item type A ', @s3_tag),
        'Test Author', 'Test Publisher', 'Book', NULL);
SET @s3_type1 = LAST_INSERT_ID();

INSERT INTO ItemType (item_title, item_author, item_publisher, item_type, item_release_date)
VALUES (CONCAT('Sprint 3 test item type B ', @s3_tag),
        'Test Author', 'Test Publisher', 'Book', NULL);
SET @s3_type2 = LAST_INSERT_ID();

INSERT INTO Item (item_id, item_type_id, location_id, item_status)
VALUES
    (@s3_item_first,     @s3_type1, @s3_loc1, 'Available'),
    (@s3_item_first + 1, @s3_type1, @s3_loc1, 'Available'),
    (@s3_item_first + 2, @s3_type1, @s3_loc1, 'Available'),
    (@s3_item_first + 3, @s3_type1, @s3_loc1, 'Available'),
    (@s3_item_first + 4, @s3_type1, @s3_loc1, 'Available'),
    (@s3_item_first + 5, @s3_type1, @s3_loc1, 'Available');

-- Six different items avoid collisions with the unique active-loan constraint.
INSERT INTO Loan (item_id, user_id, location_id, checkout_date, due_date, loan_status)
VALUES (@s3_item_first, @s3_user1, @s3_loc1, CURDATE(),
        DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'ReadyForPickup');
SET @s3_loan_history = LAST_INSERT_ID();

INSERT INTO Loan (item_id, user_id, location_id, checkout_date, due_date, loan_status)
VALUES (@s3_item_first + 1, @s3_user1, @s3_loc1, CURDATE(),
        DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'Returned');
SET @s3_loan_returned = LAST_INSERT_ID();

INSERT INTO Loan (item_id, user_id, location_id, checkout_date, due_date, loan_status)
VALUES (@s3_item_first + 2, @s3_user1, @s3_loc1, CURDATE(),
        DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'Overdue');
SET @s3_loan_overdue_reject = LAST_INSERT_ID();

INSERT INTO Loan (item_id, user_id, location_id, checkout_date, due_date, loan_status)
VALUES (@s3_item_first + 3, @s3_user1, @s3_loc1, CURDATE(),
        DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'Lost');
SET @s3_loan_lost_reject = LAST_INSERT_ID();

INSERT INTO Loan (item_id, user_id, location_id, checkout_date, due_date, loan_status)
VALUES (@s3_item_first + 4, @s3_user1, @s3_loc1, CURDATE(),
        DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'Overdue');
SET @s3_loan_overdue_valid = LAST_INSERT_ID();

INSERT INTO Loan (item_id, user_id, location_id, checkout_date, due_date, loan_status)
VALUES (@s3_item_first + 5, @s3_user1, @s3_loc1, CURDATE(),
        DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'Lost');
SET @s3_loan_lost_valid = LAST_INSERT_ID();

INSERT INTO Hold (item_type_id, user_id, location_id, queue_number,
                  hold_created_date, hold_expiry_date, hold_status)
VALUES (@s3_type1, @s3_user1, @s3_loc1, @s3_queue_first,
        CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'Waiting');
SET @s3_hold_history = LAST_INSERT_ID();

INSERT INTO Hold (item_type_id, user_id, location_id, queue_number,
                  hold_created_date, hold_expiry_date, hold_status)
VALUES (@s3_type1, @s3_user1, @s3_loc1, @s3_queue_first + 1,
        CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'Completed');
SET @s3_hold_completed = LAST_INSERT_ID();

INSERT INTO Hold (item_type_id, user_id, location_id, queue_number,
                  hold_created_date, hold_expiry_date, hold_status)
VALUES (@s3_type1, @s3_user1, @s3_loc1, @s3_queue_first + 2,
        CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'InTransit');
SET @s3_hold_transit_reject = LAST_INSERT_ID();

INSERT INTO Hold (item_type_id, user_id, location_id, queue_number,
                  hold_created_date, hold_expiry_date, hold_status)
VALUES (@s3_type1, @s3_user1, @s3_loc1, @s3_queue_first + 3,
        CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'ReadyForPickup');
SET @s3_hold_ready_reject = LAST_INSERT_ID();

INSERT INTO Hold (item_type_id, user_id, location_id, queue_number,
                  hold_created_date, hold_expiry_date, hold_status)
VALUES (@s3_type1, @s3_user1, @s3_loc1, @s3_queue_first + 4,
        CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'InTransit');
SET @s3_hold_transit_valid = LAST_INSERT_ID();

INSERT INTO Hold (item_type_id, user_id, location_id, queue_number,
                  hold_created_date, hold_expiry_date, hold_status)
VALUES (@s3_type1, @s3_user1, @s3_loc1, @s3_queue_first + 5,
        CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'ReadyForPickup');
SET @s3_hold_ready_valid = LAST_INSERT_ID();

INSERT INTO Hold (item_type_id, user_id, location_id, queue_number,
                  hold_created_date, hold_expiry_date, hold_status)
VALUES (@s3_type1, @s3_user1, @s3_loc1, @s3_queue_first + 6,
        CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY), 'Waiting');
SET @s3_hold_waiting_valid = LAST_INSERT_ID();

SELECT 'Fixtures created; running history tests' AS progress;

-- 1. History triggers should record INSERT and status changes, but not changes
--    to unrelated fields such as due_date or hold_expiry_date.
UPDATE Loan
SET loan_status = 'OnLoan'
WHERE loan_id = @s3_loan_history;

UPDATE Loan
SET due_date = DATE_ADD(due_date, INTERVAL 1 DAY)
WHERE loan_id = @s3_loan_history;

SET @s3_loan_history_count = (
    SELECT COUNT(*) FROM LoanHistory WHERE loan_id = @s3_loan_history
);
SET @s3_loan_history_initial = (
    SELECT COUNT(*) FROM LoanHistory
    WHERE loan_id = @s3_loan_history AND new_status = 'ReadyForPickup'
);
SET @s3_loan_history_updated = (
    SELECT COUNT(*) FROM LoanHistory
    WHERE loan_id = @s3_loan_history AND new_status = 'OnLoan'
);

INSERT INTO sprint3_trigger_test_results
    (test_name, expected, actual, result, details)
VALUES
    ('Loan history: insert and status update only',
     '2 rows', CONCAT(@s3_loan_history_count, ' rows'),
     IF(@s3_loan_history_count = 2
        AND @s3_loan_history_initial = 1
        AND @s3_loan_history_updated = 1, 'PASS', 'FAIL'), NULL);

UPDATE Hold
SET hold_status = 'ReadyForPickup'
WHERE hold_id = @s3_hold_history;

UPDATE Hold
SET hold_expiry_date = DATE_ADD(hold_expiry_date, INTERVAL 1 DAY)
WHERE hold_id = @s3_hold_history;

SET @s3_hold_history_count = (
    SELECT COUNT(*) FROM HoldHistory WHERE hold_id = @s3_hold_history
);
SET @s3_hold_history_initial = (
    SELECT COUNT(*) FROM HoldHistory
    WHERE hold_id = @s3_hold_history AND new_status = 'Waiting'
);
SET @s3_hold_history_updated = (
    SELECT COUNT(*) FROM HoldHistory
    WHERE hold_id = @s3_hold_history AND new_status = 'ReadyForPickup'
);

INSERT INTO sprint3_trigger_test_results
    (test_name, expected, actual, result, details)
VALUES
    ('Hold history: insert and status update only',
     '2 rows', CONCAT(@s3_hold_history_count, ' rows'),
     IF(@s3_hold_history_count = 2
        AND @s3_hold_history_initial = 1
        AND @s3_hold_history_updated = 1, 'PASS', 'FAIL'), NULL);

SELECT 'History tests complete; running Loan validation tests' AS progress;

-- 2. Loan immutable identity fields.
CALL Sprint3RunTriggerTest(
    'Reject changing Loan.item_id',
    CONCAT('UPDATE Loan SET item_id = ', @s3_item_first + 1,
           ' WHERE loan_id = ', @s3_loan_history),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Reject changing Loan.user_id',
    CONCAT('UPDATE Loan SET user_id = ', @s3_user2,
           ' WHERE loan_id = ', @s3_loan_history),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Reject changing Loan.checkout_date',
    CONCAT('UPDATE Loan SET checkout_date = DATE_SUB(CURDATE(), INTERVAL 1 DAY) WHERE loan_id = ',
           @s3_loan_history),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Reject changing Loan.location_id',
    CONCAT('UPDATE Loan SET location_id = ', @s3_loc2,
           ' WHERE loan_id = ', @s3_loan_history),
    'REJECT');

-- 3. Loan status transitions.
CALL Sprint3RunTriggerTest(
    'Reject Returned loan to OnLoan',
    CONCAT('UPDATE Loan SET loan_status = ''OnLoan'' WHERE loan_id = ', @s3_loan_returned),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Reject Overdue loan to ReadyForPickup',
    CONCAT('UPDATE Loan SET loan_status = ''ReadyForPickup'' WHERE loan_id = ', @s3_loan_overdue_reject),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Reject Lost loan to Overdue',
    CONCAT('UPDATE Loan SET loan_status = ''Overdue'' WHERE loan_id = ', @s3_loan_lost_reject),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Allow Overdue loan to Returned',
    CONCAT('UPDATE Loan SET loan_status = ''Returned'' WHERE loan_id = ', @s3_loan_overdue_valid),
    'ACCEPT');
CALL Sprint3RunTriggerTest(
    'Allow Overdue loan to Lost',
    CONCAT('UPDATE Loan SET loan_status = ''Lost'' WHERE loan_id = ', @s3_loan_overdue_valid),
    'ACCEPT');
CALL Sprint3RunTriggerTest(
    'Allow Lost loan to Returned',
    CONCAT('UPDATE Loan SET loan_status = ''Returned'' WHERE loan_id = ', @s3_loan_lost_valid),
    'ACCEPT');

SELECT 'Loan tests complete; running Hold validation tests' AS progress;

-- 4. Hold immutable identity fields.
CALL Sprint3RunTriggerTest(
    'Reject changing Hold.item_type_id',
    CONCAT('UPDATE Hold SET item_type_id = ', @s3_type2,
           ' WHERE hold_id = ', @s3_hold_history),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Reject changing Hold.user_id',
    CONCAT('UPDATE Hold SET user_id = ', @s3_user2,
           ' WHERE hold_id = ', @s3_hold_history),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Reject changing Hold.hold_created_date',
    CONCAT('UPDATE Hold SET hold_created_date = DATE_SUB(CURDATE(), INTERVAL 1 DAY) WHERE hold_id = ',
           @s3_hold_history),
    'REJECT');

-- 5. Hold status transitions.
CALL Sprint3RunTriggerTest(
    'Reject Completed hold to Waiting',
    CONCAT('UPDATE Hold SET hold_status = ''Waiting'' WHERE hold_id = ', @s3_hold_completed),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Reject InTransit hold to Waiting',
    CONCAT('UPDATE Hold SET hold_status = ''Waiting'' WHERE hold_id = ', @s3_hold_transit_reject),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Reject ReadyForPickup hold to Waiting',
    CONCAT('UPDATE Hold SET hold_status = ''Waiting'' WHERE hold_id = ', @s3_hold_ready_reject),
    'REJECT');
CALL Sprint3RunTriggerTest(
    'Allow InTransit hold to ReadyForPickup',
    CONCAT('UPDATE Hold SET hold_status = ''ReadyForPickup'' WHERE hold_id = ', @s3_hold_transit_valid),
    'ACCEPT');
CALL Sprint3RunTriggerTest(
    'Allow InTransit hold to Completed',
    CONCAT('UPDATE Hold SET hold_status = ''Completed'' WHERE hold_id = ', @s3_hold_transit_valid),
    'ACCEPT');
CALL Sprint3RunTriggerTest(
    'Allow ReadyForPickup hold to Completed',
    CONCAT('UPDATE Hold SET hold_status = ''Completed'' WHERE hold_id = ', @s3_hold_ready_valid),
    'ACCEPT');
CALL Sprint3RunTriggerTest(
    'Allow Waiting hold to ReadyForPickup',
    CONCAT('UPDATE Hold SET hold_status = ''ReadyForPickup'' WHERE hold_id = ', @s3_hold_waiting_valid),
    'ACCEPT');

SELECT 'All tests executed; results follow' AS progress;

SELECT test_name, expected, actual, result, details
FROM sprint3_trigger_test_results
ORDER BY CASE result WHEN 'FAIL' THEN 1 WHEN 'PASS' THEN 2 ELSE 3 END, test_name;

SELECT
    COUNT(*) AS total_tests,
    SUM(result = 'PASS') AS passed,
    SUM(result = 'FAIL') AS failed
FROM sprint3_trigger_test_results;

-- Remove all fixture rows and history rows created during the test run.
-- The MEMORY temporary results table is not affected by this rollback.
ROLLBACK;

DROP PROCEDURE IF EXISTS Sprint3RunTriggerTest;

SELECT 'Test fixtures rolled back. Results are shown above.' AS cleanup_status;
DROP TEMPORARY TABLE IF EXISTS sprint3_trigger_test_results;
