import mysql.connector
from mysql.connector import Error

from data_objects import ItemType, Location, User


class SQLResult():
    def __init__(self, header : tuple, rows : list[tuple], id_rows : list[tuple]|None=None):
        self.header : tuple = header
        self.rows : list[tuple] = rows
        self.links : tuple|None = ()
        self.id_rows : list[tuple]|None = id_rows
    
    def link_columns(self, links : tuple):
        self.links = links


class LinkableSQLResult():
    def __init__(self, header : tuple, rows : list[tuple]):
        self.header = dict.fromkeys(header)
        self.all_data = rows
        self.rows = []
        self.id_rows = []

        for data in rows:
            self.id_rows.append(tuple([x for i, x in enumerate(data) if i % 2 == 0]))
            self.rows.append(tuple([x for i, x in enumerate(data) if i % 2 == 1]))
    
    def __getitem__(self, index):
        return self.header[index]
    
    def __setitem__(self, index, value):
        if index in self.header:
            self.header[index] = value

    # def link(self, column, function):
    #     if column in self.header:
    #         self.header[column] = function

class SQLExecutor():

    LOCATION_ITEM_QUERY = """
SELECT
    LEFT(it.item_title, 150),
    it.item_author,
    it.item_type,
    CONCAT(SUM(CASE WHEN i.item_status = 'Available' THEN 1 ELSE 0 END), '/', COUNT(*))
FROM Item i
JOIN ItemType it
ON (i.item_type_id = it.item_type_id)
WHERE i.location_id = {location_id}
GROUP BY i.item_type_id
"""

    LOCATION_ITEM_ID_QUERY = """
SELECT
    it.item_type_id,
    NULL,
    NULL,
    NULL
FROM Item i
JOIN ItemType it
ON (i.item_type_id = it.item_type_id)
WHERE i.location_id = {location_id}
GROUP BY i.item_type_id
"""

    HOLD_QUERY = """
SELECT
    u.user_name,
    it.item_title,
    l.location_name,
    h.queue_number,
    h.hold_status,
    h.hold_created_date,
    h.hold_expiry_date
FROM Hold h
JOIN User u
ON h.user_id = u.user_id
JOIN Location l
ON h.location_id = l.location_id
JOIN ItemType it
ON h.item_type_id = it.item_type_id
"""

    USER_HOLD_QUERY = """
SELECT
    u.user_name,
    it.item_title,
    l.location_name,
    h.queue_number,
    h.hold_status,
    h.hold_created_date,
    h.hold_expiry_date
FROM Hold h
JOIN User u
ON h.user_id = u.user_id
JOIN Location l
ON h.location_id = l.location_id
JOIN ItemType it
ON h.item_type_id = it.item_type_id
WHERE u.user_id = {user_id}
ORDER BY h.hold_created_date DESC
"""

    LOAN_QUERY = """
SELECT
    u.user_name,
    it.item_title,
    loc.location_name,
    l.checkout_date,
    l.due_date,
    l.loan_status
FROM Loan l
JOIN User u
ON l.user_id = u.user_id
JOIN Location loc
ON l.location_id = loc.location_id
JOIN Item i
ON l.item_id = i.item_id
JOIN ItemType it
ON i.item_type_id = it.item_type_id
"""

    ITEM_QUERY = """
SELECT 
    it.item_title, 
    it.item_type, 
    l.location_name, 
    i.item_status
FROM Item i
JOIN ItemType it
ON i.item_type_Id = it.item_type_id
JOIN Location l
ON i.location_id = l.location_id
"""

    MOST_LOANED_ITEMS = """
SELECT
    LEFT(it.item_title, 150),
    it.item_type,
    loc.location_name,
    COUNT(*)
FROM Item i
JOIN ItemType it
ON (i.item_type_id = it.item_type_id)
JOIN Location loc
ON (i.location_id = loc.location_id)
JOIN Loan l
ON (i.item_id = l.item_id)
GROUP BY i.item_id
HAVING COUNT(*) > 10
ORDER BY COUNT(*) DESC
"""

    LEAST_LOANED_ITEMS = """
SELECT
    LEFT(it.item_title, 150),
    it.item_type,
    loc.location_name,
    COUNT(*)
FROM Item i
JOIN ItemType it
ON (i.item_type_id = it.item_type_id)
JOIN Location loc
ON (i.location_id = loc.location_id)
JOIN Loan l
ON (i.item_id = l.item_id)
GROUP BY i.item_id
HAVING COUNT(*) <= 3
ORDER BY COUNT(*) ASC
"""

    MOST_HELD_ITEMS = """
SELECT
    LEFT(it.item_title, 150),
    it.item_type,
    COUNT(*)
FROM ItemType it
JOIN Hold h
ON (it.item_type_id = h.item_type_id)
GROUP BY it.item_type_id
HAVING COUNT(*) > 10
ORDER BY COUNT(*) DESC
"""

    LEAST_HELD_ITEMS = """
SELECT
    LEFT(it.item_title, 150),
    it.item_type,
    COUNT(*)
FROM ItemType it
JOIN Hold h
ON (it.item_type_id = h.item_type_id)
GROUP BY it.item_type_id
HAVING COUNT(*) <= 3
ORDER BY COUNT(*) ASC
"""

    POPULAR_GENRES = """
SELECT 
    g.genre_name,
    COUNT(*)
FROM Genre g
JOIN ItemGenre ig
ON (g.genre_id = ig.genre_id)
GROUP BY g.genre_id
HAVING COUNT(*) > 1
ORDER BY COUNT(*) DESC
"""


    ITEM_HOLD_HISTORY = """
SELECT
    u.user_name,
    LEFT(it.item_title, 150),
    l.location_name,
    h.hold_created_date,
    h.hold_status
FROM Hold h
JOIN ItemType it
ON (h.item_type_id = it.item_type_id)
JOIN User u 
ON (h.user_id = u.user_id)
JOIN Location l
ON (h.location_id = l.location_id)
WHERE h.item_type_id = {item_type_id}
ORDER BY h.hold_created_date DESC
"""

    ITEM_LOAN_HISTORY = """
SELECT
    u.user_name,
    LEFT(it.item_title, 150),
    loc.location_name,
    l.checkout_date,
    l.due_date,
    l.loan_status
FROM Loan l
JOIN Item i
ON (l.item_id = i.item_id)
JOIN ItemType it
ON (i.item_type_id = it.item_type_id)
JOIN User u 
ON (l.user_id = u.user_id)
JOIN Location loc
ON (l.location_id = loc.location_id)
WHERE l.item_id = {item_id}
ORDER BY l.checkout_date DESC
"""

    USER_HOLD_HISTORY = """
SELECT
    u.user_name,
    LEFT(it.item_title, 150),
    l.location_name,
    h.hold_created_date,
    h.hold_status
FROM Hold h
JOIN ItemType it
ON (h.item_type_id = it.item_type_id)
JOIN User u 
ON (h.user_id = u.user_id)
JOIN Location l
ON (h.location_id = l.location_id)
WHERE u.user_id = {user_id}
ORDER BY h.hold_created_date DESC
"""

    USER_LOAN_HISTORY = """
SELECT
    u.user_name,
    LEFT(it.item_title, 150),
    loc.location_name,
    l.checkout_date,
    l.due_date,
    l.loan_status
FROM Loan l
JOIN Item i
ON (l.item_id = i.item_id)
JOIN ItemType it
ON (i.item_type_id = it.item_type_id)
JOIN User u 
ON (l.user_id = u.user_id)
JOIN Location loc
ON (l.location_id = loc.location_id)
WHERE u.user_id = {user_id}
ORDER BY l.checkout_date DESC
"""



    # Cleaned up queries:

    LOCATION_ITEMS_QUERY = """
SELECT
    NULL, ROW_NUMBER() OVER(ORDER BY it.item_type_id ASC),
    i.item_type_id, LEFT(it.item_title, 150),
    NULL, it.item_author,
    NULL, it.item_type,
    NULL, CONCAT(SUM(CASE WHEN i.item_status = 'Available' THEN 1 ELSE 0 END), '/', COUNT(*))
FROM Item i
JOIN ItemType it
ON (i.item_type_id = it.item_type_id)
WHERE i.location_id = {location_id}
GROUP BY i.item_type_id
ORDER BY it.item_type_id ASC
"""

    # Select all users in the database. Links user name to the user id
    USER_QUERY = """
SELECT
    NULL,       ROW_NUMBER() OVER(),
    user_id,    user_name, 
    NULL,       user_email, 
    NULL,       user_status 
FROM User
"""


    # Get all the currently active loans for a specific user 
    CURRENT_USER_LOANS = """
SELECT
    l.loan_id,          ROW_NUMBER() OVER(ORDER BY l.checkout_date DESC),
    i.item_id,          LEFT(it.item_title, 150),
    loc.location_id,    loc.location_name,
    NULL,               l.checkout_date,
    NULL,               l.due_date
FROM Loan l
JOIN Item i
ON (l.item_id = i.item_id)
JOIN ItemType it
ON (i.item_type_id = it.item_type_id)
JOIN User u 
ON (l.user_id = u.user_id)
JOIN Location loc
ON (l.location_id = loc.location_id)
WHERE u.user_id = {user_id} AND l.loan_status = 'OnLoan'
ORDER BY l.checkout_date DESC
"""

    # Get all currently active holds for a specific user
    CURRENT_USER_HOLDS = """
SELECT
    h.hold_id,          ROW_NUMBER() OVER(ORDER BY h.hold_created_date DESC),
    it.item_type_id,    LEFT(it.item_title, 150),
    l.location_id,      l.location_name,
    NULL,               h.queue_number,
    NULL,               h.hold_created_date
FROM Hold h
JOIN ItemType it
ON (h.item_type_id = it.item_type_id)
JOIN User u 
ON (h.user_id = u.user_id)
JOIN Location l
ON (h.location_id = l.location_id)
WHERE u.user_id = {user_id} AND h.hold_status = 'Waiting'
ORDER BY h.hold_created_date DESC
"""

    # Get all non-active loans for a specific user
    PAST_USER_LOANS = """
SELECT
    l.loan_id,          ROW_NUMBER() OVER(ORDER BY l.checkout_date DESC),
    i.item_id,          LEFT(it.item_title, 150),
    loc.location_id,    loc.location_name,
    NULL,               l.checkout_date,
    NULL,               l.due_date
FROM Loan l
JOIN Item i
ON (l.item_id = i.item_id)
JOIN ItemType it
ON (i.item_type_id = it.item_type_id)
JOIN User u 
ON (l.user_id = u.user_id)
JOIN Location loc
ON (l.location_id = loc.location_id)
WHERE u.user_id = {user_id} AND l.loan_status <> 'OnLoan'
ORDER BY l.checkout_date DESC
"""

    # Get all non-active holds for a specific user 
    PAST_USER_HOLDS = """
SELECT
    h.hold_id,          ROW_NUMBER() OVER(ORDER BY h.hold_created_date DESC),
    it.item_type_id,    LEFT(it.item_title, 150),
    l.location_id,      l.location_name,
    NULL,               h.queue_number,
    NULL,               h.hold_created_date
FROM Hold h
JOIN ItemType it
ON (h.item_type_id = it.item_type_id)
JOIN User u 
ON (h.user_id = u.user_id)
JOIN Location l
ON (h.location_id = l.location_id)
WHERE u.user_id = {user_id} AND h.hold_status <> 'Waiting'
ORDER BY h.hold_created_date DESC
"""

    # Get the names of all the genres of a specific item type
    ITEM_TYPE_GENRES = """
SELECT
    g.genre_id, ROW_NUMBER() OVER(ORDER BY g.genre_name ASC),
    g.genre_id, g.genre_name
FROM Genre g
JOIN ItemGenre ig
ON (g.genre_id = ig.genre_id)
WHERE ig.item_type_id = {item_type_id}
ORDER BY g.genre_name ASC
"""

    # Get all of the collections a specific item type is in
    ITEM_TYPE_COLLECTION = """
SELECT
    NULL,               ROW_NUMBER() OVER(ORDER BY ic.collection_name ASC),
    ic.collection_id,   ic.collection_name,
    NULL,               itc.series_position
FROM ItemCollection ic
JOIN ItemTypeCollection itc
ON (ic.collection_id = itc.collection_id)
WHERE itc.item_type_id = {item_type_id}
ORDER BY ic.collection_name ASC
"""

    # Get all of the holds for a specific item type
    ITEM_TYPE_HOLDS = """
SELECT
    h.hold_id,      ROW_NUMBER() OVER(ORDER BY h.hold_created_date DESC),
    u.user_id,      u.user_name,
    l.location_id,  l.location_name,
    NULL,           h.hold_status,
    NULL,           h.queue_number,
    NULL,           h.hold_created_date
FROM Hold h
JOIN ItemType it
ON (h.item_type_id = it.item_type_id)
JOIN User u 
ON (h.user_id = u.user_id)
JOIN Location l
ON (h.location_id = l.location_id)
WHERE h.item_type_id = {item_type_id}
ORDER BY h.hold_created_date DESC
"""

    # Get all copies of the specific item type across all locations
    # Counts the number of availables and total copies
    ITEM_TYPE_COPIES = """
SELECT
    NULL,           ROW_NUMBER() OVER(ORDER BY l.location_name ASC),
    l.location_id,  l.location_name,
    NULL,           CONCAT(SUM(CASE WHEN i.item_status = 'Available' THEN 1 ELSE 0 END), '/', COUNT(*))
FROM Item i
JOIN ItemType it
ON (i.item_type_id = it.item_type_id)
JOIN Location l
ON (i.location_id = l.location_id)
WHERE i.item_type_id = {item_type_id}
GROUP BY i.location_id
ORDER BY l.location_name ASC
"""


    def __init__(self):

        # If you don't want to used a connection info document, you can uncomment this, replace the strings with the information,
        # and comment the try except block further down
        # If you do this, make sure not to commit, so that you don't mess up anyone else

        # self.connection = mysql.connector.connect(
        #     host="hostname",
        #     user="username",
        #     password="password",
        #     database="database"
        # )

        try:
            with open("python/connection_info.txt", "r") as f:
                lines = [s.strip() for s in f.readlines()]
                host_arg, user_arg, password_arg, database_arg = lines[0], lines[1], lines[2], lines[3]
            
            self.connection = mysql.connector.connect(
                host=host_arg,
                user=user_arg,
                password=password_arg,
                database=database_arg
            )

            if self.connection.is_connected():
                self.cursor = self.connection.cursor()
            else:
                print("Could not connect")

        except Error as e:
            print(f"Error while connecting: {e}")

    def is_connected(self) -> bool:
        return self.connection.is_connected()

    def close(self):
        if 'connection' in locals() and self.connection.is_connected():
            self.connection.close()
            self.cursor.close()

    def query(self, query):
        if not self.connection.is_connected():
            return []
        
        self.cursor.execute(query)
        records = self.cursor.fetchall()
        return records

    def select(self, target, source):
        if not self.connection.is_connected():
            return []
        
        query = f"SELECT {target} FROM {source};"
        self.cursor.execute(query)
        records = self.cursor.fetchall()
        return records

    def get_users(self) -> LinkableSQLResult:
        header = ("", "Username", "User Email", "User Status")
        rows = self.query(SQLExecutor.USER_QUERY)
        return LinkableSQLResult(header, rows)

    def get_holds(self) -> SQLResult:
        header = ("User", "Title", "Location", "#", "Status", "Created", "Expires")
        rows = self.query(SQLExecutor.HOLD_QUERY)
        return SQLResult(header, rows)

    def get_user_holds(self, user_id) -> SQLResult:
        header = ("User", "Title", "Location", "#", "Status", "Created", "Expires")
        rows = self.query(SQLExecutor.USER_HOLD_QUERY.replace("{user_id}", str(user_id)))
        return SQLResult(header, rows)

    def get_loans(self) -> SQLResult:
        header = ("User", "Title", "Location", "Checkout Date", "Due Date", "Status")
        rows = self.query(SQLExecutor.LOAN_QUERY)
        return SQLResult(header, rows)

    def get_items(self) -> SQLResult:
        header = ("Item Title", "Type", "Location", "Status")
        rows = self.query(SQLExecutor.ITEM_QUERY)
        return SQLResult(header, rows)
    
    def get_items_from_location(self, location_id) -> SQLResult:
        header = ("Title", "Author", "Type", "Copies Available")
        rows = self.query(SQLExecutor.LOCATION_ITEM_QUERY.replace("{location_id}", str(location_id)))
        id_rows = self.query(SQLExecutor.LOCATION_ITEM_ID_QUERY.replace("{location_id}", str(location_id)))
        return SQLResult(header, rows, id_rows)

    def get_item_types(self) -> SQLResult:
        header = ("item_title", "item_author", "item_release_date", "item_type")
        rows = self.query("SELECT item_title, item_author, item_release_date, item_type FROM ItemType")
        return SQLResult(header, rows)

    def get_most_loaned_items(self) -> SQLResult:
        header = ("Title", "Type", "Location", "Times loaned")
        rows = self.query(SQLExecutor.MOST_LOANED_ITEMS)
        return SQLResult(header, rows)

    def get_least_loaned_items(self) -> SQLResult:
        header = ("Title", "Type", "Location", "Times loaned")
        rows = self.query(SQLExecutor.LEAST_LOANED_ITEMS)
        return SQLResult(header, rows)

    def get_most_held_items(self) -> SQLResult:
        header = ("Title", "Type", "Times held")
        rows = self.query(SQLExecutor.MOST_HELD_ITEMS)
        return SQLResult(header, rows)

    def get_least_held_items(self) -> SQLResult:
        header = ("Title", "Type", "Times held")
        rows = self.query(SQLExecutor.LEAST_HELD_ITEMS)
        return SQLResult(header, rows)

    def get_locations(self) -> SQLResult:
        header = ("Location", "Address")
        rows = self.query("SELECT location_name, address FROM Location")
        return SQLResult(header, rows)

    def get_genres(self) -> SQLResult:
        header = ("Genre",)
        rows = self.query("SELECT genre_name FROM Genre")
        return SQLResult(header, rows)

    def get_popular_genres(self) -> SQLResult:
        header = ("Genre", "Number of items")
        rows = self.query(SQLExecutor.POPULAR_GENRES)
        return SQLResult(header, rows)
    
    def get_item_loan_history(self, item_id) -> SQLResult:
        header = ("User", "Title", "Location", "Checkout", "Return", "Status")
        rows = self.query(SQLExecutor.ITEM_LOAN_HISTORY.replace("{item_id}", str(item_id)))
        return SQLResult(header, rows)

    def get_item_hold_history(self, item_type_id) -> SQLResult:
        header = ("User", "Title", "Location", "Created", "Status")
        rows = self.query(SQLExecutor.ITEM_HOLD_HISTORY.replace("{item_type_id}", str(item_type_id)))
        return SQLResult(header, rows)

    def get_user_loan_history(self, user_id) -> SQLResult:
        header = ("User", "Title", "Location", "Checkout", "Return", "Status")
        rows = self.query(SQLExecutor.USER_LOAN_HISTORY.replace("{user_id}", str(user_id)))
        return SQLResult(header, rows)

    def get_user_hold_history(self, user_id) -> SQLResult:
        header = ("User", "Title", "Location", "Created", "Status")
        rows = self.query(SQLExecutor.USER_HOLD_HISTORY.replace("{user_id}", str(user_id)))
        return SQLResult(header, rows)

    def get_location_info(self, location_id) -> Location:
        simple_data = self.query(f"SELECT location_name, address FROM Location WHERE location_id = {str(location_id)}")[0]

        items_data = self.query(SQLExecutor.LOCATION_ITEMS_QUERY.replace("{location_id}", str(location_id)))
        items_header = ("", "Title", "Author", "Type", "Copies Available")

        return Location(
            simple_data[0],
            simple_data[1],
            LinkableSQLResult(items_header, items_data)
        )

    def get_user_info(self, user_id) -> User:
        user_data = self.query(f"SELECT user_name, user_email, user_status FROM User WHERE user_id = {str(user_id)}")[0]

        current_loan_data = self.query(SQLExecutor.CURRENT_USER_LOANS.replace("{user_id}", str(user_id)))
        current_loan_header = ("", "Item Title", "Location", "Checkout Date", "Due Date")

        current_hold_data = self.query(SQLExecutor.CURRENT_USER_HOLDS.replace("{user_id}", str(user_id)))
        current_hold_header = ("", "Item Title", "Location", "Queue Position", "Creation Date")

        past_loan_data = self.query(SQLExecutor.PAST_USER_LOANS.replace("{user_id}", str(user_id)))
        past_loan_header = ("", "Item Title", "Location", "Checkout Date", "Due Date")

        past_hold_data = self.query(SQLExecutor.PAST_USER_HOLDS.replace("{user_id}", str(user_id)))
        past_hold_header = ("", "Item Title", "Location", "Queue Position", "Creation Date")

        return User(
            user_data[0],
            user_data[1],
            user_data[2],
            LinkableSQLResult(current_loan_header, current_loan_data),
            LinkableSQLResult(current_hold_header, current_hold_data),
            LinkableSQLResult(past_loan_header, past_loan_data),
            LinkableSQLResult(past_hold_header, past_hold_data)
        )

    def get_item_type_info(self, item_type_id) -> ItemType:
        
        simple_data = self.query(f"SELECT item_title, item_author, item_publisher, item_type, item_release_date FROM ItemType WHERE item_type_id = {str(item_type_id)}")[0]

        genre_data = self.query(SQLExecutor.ITEM_TYPE_GENRES.replace("{item_type_id}", str(item_type_id)))
        genre_header = ("", "Genre")

        collection_data = self.query(SQLExecutor.ITEM_TYPE_COLLECTION.replace("{item_type_id}", str(item_type_id)))
        collection_header = ("", "Collection", "Position")

        holds_data = self.query(SQLExecutor.ITEM_TYPE_HOLDS.replace("{item_type_id}", str(item_type_id)))
        holds_header = ("", "User", "Location", "Status", "Position", "Date Created")

        copies_data = self.query(SQLExecutor.ITEM_TYPE_COPIES.replace("{item_type_id}", str(item_type_id)))
        copies_header = ("", "Location", "Copies Available")

        return ItemType(
            simple_data[0],
            simple_data[1],
            simple_data[2],
            simple_data[3],
            simple_data[4],
            LinkableSQLResult(genre_header, genre_data),
            LinkableSQLResult(collection_header, collection_data),
            LinkableSQLResult(holds_header, holds_data),
            LinkableSQLResult(copies_header, copies_data)
        )