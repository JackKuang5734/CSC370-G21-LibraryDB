USE csc370;

CREATE TABLE LoanHistory (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    loan_id INT NOT NULL,
    new_status ENUM('ReadyForPickup', 'OnLoan', 'Returned', 'Overdue', 'Lost'),
    update_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (loan_id) REFERENCES Loan(loan_id)
);

CREATE TABLE HoldHistory (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    hold_id INT NOT NULL,
    new_status ENUM('Waiting', 'ReadyForPickup', 'Completed', 'InTransit'),
    update_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hold_id) REFERENCES Hold(hold_id)
);

DELIMITER //

CREATE TRIGGER UpdateLoanHistory
	AFTER UPDATE ON Loan
	FOR EACH ROW
    BEGIN
		IF NEW.loan_status <> OLD.loan_status THEN
            INSERT INTO LoanHistory
				(loan_id, new_status)
			VALUES
				(NEW.loan_id, NEW.loan_status);
		END IF;
	END;
//

CREATE TRIGGER InsertLoanHistory
	AFTER INSERT ON Loan
	FOR EACH ROW
    BEGIN
		INSERT INTO LoanHistory
			(loan_id, new_status)
		VALUES
			(NEW.loan_id, NEW.loan_status);		
	END;
//

CREATE TRIGGER PreventLoanIdentityChange
	BEFORE UPDATE ON Loan
	FOR EACH ROW
	BEGIN
		IF NEW.item_id <> OLD.item_id
		   OR NEW.user_id <> OLD.user_id
		   OR NEW.checkout_date <> OLD.checkout_date
		   OR NEW.location_id <> OLD.location_id THEN

			SIGNAL SQLSTATE '45000'
			SET MESSAGE_TEXT = 'Historical loan information cannot be modified';

		END IF;
	END //

CREATE TRIGGER ValidateLoanStatusChange
	BEFORE UPDATE ON Loan
	FOR EACH ROW
    BEGIN
		IF OLD.loan_status = 'Returned' AND NEW.loan_status <> 'Returned' THEN
			SIGNAL SQLSTATE '45000'
			SET MESSAGE_TEXT = 'Returned loan status cannot be modified';
		ELSEIF OLD.loan_status = 'Overdue' AND NEW.loan_status NOT IN ('Returned', 'Lost', 'Overdue') THEN
			SIGNAL SQLSTATE '45000'
			SET MESSAGE_TEXT = 'Overdue loan status may only be changed to Returned or Lost';
		ELSEIF OLD.loan_status = 'Lost' AND NEW.loan_status NOT IN ('Returned', 'Lost') THEN
			SIGNAL SQLSTATE '45000'
			SET MESSAGE_TEXT = 'Lost loan status may only be changed to Returned';
		END IF;
	END //

CREATE TRIGGER UpdateHoldHistory
	AFTER UPDATE ON Hold
	FOR EACH ROW
    BEGIN
		IF NEW.hold_status <> OLD.hold_status THEN
            INSERT INTO HoldHistory
				(hold_id, new_status)
			VALUES
				(NEW.hold_id, NEW.hold_status);
		END IF;
	END;
//

CREATE TRIGGER InsertHoldHistory
	AFTER INSERT ON Hold
	FOR EACH ROW
    BEGIN
		INSERT INTO HoldHistory
			(hold_id, new_status)
		VALUES
			(NEW.hold_id, NEW.hold_status);		
	END //

CREATE TRIGGER PreventHoldIdentityChange
	BEFORE UPDATE ON Hold
	FOR EACH ROW
	BEGIN
		IF NEW.item_type_id <> OLD.item_type_id
		   OR NEW.user_id <> OLD.user_id
		   OR NEW.hold_created_date <> OLD.hold_created_date THEN

			SIGNAL SQLSTATE '45000'
			SET MESSAGE_TEXT = 'Historical hold information cannot be modified';

		END IF;
	END //
    
CREATE TRIGGER ValidateHoldStatusChange
	BEFORE UPDATE ON Hold
	FOR EACH ROW
    BEGIN
		IF OLD.hold_status = 'Completed' AND NEW.hold_status <> 'Completed' THEN
			SIGNAL SQLSTATE '45000'
			SET MESSAGE_TEXT = 'Completed hold status cannot be modified';
		ELSEIF OLD.hold_status = 'InTransit' AND NEW.hold_status NOT IN ('ReadyForPickup', 'InTransit', 'Completed') THEN
			SIGNAL SQLSTATE '45000'
			SET MESSAGE_TEXT = 'InTransit hold status may only be changed to ReadyForPickup, or Completed';
		ELSEIF OLD.hold_status = 'ReadyForPickup' AND NEW.hold_status NOT IN ('ReadyForPickup', 'Completed') THEN
			SIGNAL SQLSTATE '45000'
			SET MESSAGE_TEXT = 'ReadyForPickup hold status may only be changed to Completed';
		END IF;
	END //

DELIMITER ;