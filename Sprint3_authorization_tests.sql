-- Sprint 3: manual authorization tests
-- Run after Sprint3_acid_fixes.sql and Sprint3_authorization.sql.
-- IMPORTANT: Do not execute the entire file at once.
-- Connect as the account indicated in each section and run statements individually.
-- Expected permission errors are successful tests; no library records are changed.

-- 1. Connect as user@localhost.
SELECT CURRENT_USER();
SHOW GRANTS;
SELECT * FROM csc370.catalogue LIMIT 5; -- Expected: success
SELECT user_id FROM csc370.User LIMIT 5; -- Expected: SELECT denied
SELECT item_id FROM csc370.Loan LIMIT 5; -- Expected: SELECT denied
CALL csc370.checkout_item(NULL, NULL, 21); -- Expected: EXECUTE denied

-- 2. Connect as staff@localhost.
SELECT CURRENT_USER();
SHOW GRANTS;
SELECT * FROM csc370.Loan LIMIT 5; -- Expected: success
UPDATE csc370.Loan SET loan_status = 'Returned' WHERE 1 = 0; -- Expected: UPDATE denied
DELETE FROM csc370.Loan WHERE 1 = 0; -- Expected: DELETE denied
-- NULL item_id cannot match an Item primary key. The procedure rolls back.
CALL csc370.checkout_item(NULL, NULL, 21); -- Expected: Item does not exist (not EXECUTE denied)

-- 3. Connect as root. Confirm user has no pre-existing Location privilege.
SHOW GRANTS FOR 'user'@'localhost';
-- Only proceed if this is a dedicated test account and Location access is absent.
GRANT SELECT ON csc370.Location TO 'user'@'localhost';

-- 4. Reconnect as user@localhost.
SELECT CURRENT_USER();
SELECT * FROM csc370.Location LIMIT 5; -- Expected: success

-- 5. Reconnect as root to remove the temporary privilege.
REVOKE SELECT ON csc370.Location FROM 'user'@'localhost';
SHOW GRANTS FOR 'user'@'localhost';

-- 6. Reconnect as user@localhost.
SELECT CURRENT_USER();
SELECT * FROM csc370.Location LIMIT 5; -- Expected: SELECT denied
SELECT * FROM csc370.catalogue LIMIT 5; -- Expected: success
-- If interrupted after step 3, execute step 5 as root to restore the original grants.
