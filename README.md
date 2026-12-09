# CSC 370 Group 21 - Library Database

A MySQL-backed information system for running a library. It stores books, CDs, audiobooks, ebooks, e-audiobooks, video games, and DVDs, tracks multiple copies across locations, and manages user loans and holds (including hold queues).

Built for CSC 370, Fall 2026. Team: Carmen Edora, Elliot Fox, Erica Ngo, Jack Kuang.

## What it does

The database is designed to support the following requirements:

- Store items of several types (book, CD, audiobook) with relevant attributes
- Store multiple physical or digital copies of the same title at different locations
- Keep current and historical loans and holds on each user account
- Keep holds in a queue per item type and location, with queue numbers
- Track hold status (waiting, ready for pickup, in transit, completed), hold created date, and hold expiry date
- Track loan status (ready for pickup, on loan, returned, overdue, lost), checkout date, due date, and user
- Group item types into collections, such as a book series, with an optional position in the collection

### ERD

<img width="928" height="662" alt="ERD" src="https://github.com/user-attachments/assets/d9b489ef-02b6-489d-a0a6-c0e02648c79c" />

### Entities

| Table | Primary key | Description |
|---|---|---|
| `User` | `user_id` | A library account holder: name, email, account status |
| `ItemType` | `item_type_id` | A title-level record shared by all copies: title, author, publisher, media type, release date |
| `Item` | `item_id` | A single copy of an ItemType at a location, with a status |
| `Location` | `location_id` | A library branch: name and address |
| `Loan` | `loan_id` | A checkout of one item by one user, with checkout date, due date, and status |
| `Hold` | `hold_id` | A user's place in the queue for an item type at a location, with queue number, created and expiry dates, and status |
| `Genre` | `genre_id` | A genre name (unique) |
| `ItemCollection` | `collection_id` | A named group of item types, such as a book series: name and description |
| `ItemTypeCollection` | `item_type_id`, `collection_id` | Links an ItemType to a collection, with an optional `series_position` |

### Relationships

- `IsGenre` links Genres to ItemTypes that are that genre. Many-to-many relationship
- `IsType` links an Item to the ItemType it is a copy of. Many-to-one relationship
- `AtLocation` links an Item to the Location it belongs to. Many-to-one relationship
- `HeldBy` links a Hold to the User that made the hold. Many-to-one relationship
- `HeldAt` links a Hold to the Location the hold was made at. Many-to-one relationship
- `HoldsItem` links a Hold to the ItemType it is for. Many-to-one relationship
- `LoanedBy` links a Loan to the User that made the hold. Many-to-one relationship
- `LoanedAt` links a Loan to the Location the loan was made at. Many-to-one relationship
- `LoansItem` links a Loan to the Item it is for. Many-to-one relationship
- `InCollection` links ItemTypes to the ItemCollections they belong to. Many-to-many relationship

### Functional dependencies

Each table's primary key determines every other attribute in that table:

```
user_id      -> user_name, user_email, user_status
loan_id      -> item_id, user_id, location_id, checkout_date, due_date, loan_status
hold_id      -> item_type_id, user_id, location_id, queue_number, hold_created_date, hold_expiry_date, hold_status
location_id  -> location_name, address
item_id      -> item_type_id, location_id, item_status
item_type_id -> item_title, item_author, item_publisher, item_type, item_release_date
genre_id     -> genre_name
collection_id -> collection_name, collection_description
item_type_id, collection_id -> series_position
collection_id, series_position -> item_type_id
```
ItemGenre has a composite key and no other attributes, so it has no non-trivial dependencies.
ItemTypeCollection has a composite key, and series_position depends on the whole key.

## Setup

These steps are for Ubuntu. Commands that start with `sudo mysql` use your Linux login password, not a MySQL password.

1. Requirements: MySQL 8.0 or later.
2. Clone the repo and move into it:
```
   git clone https://github.com/JackKuang5734/CSC370-G21-LibraryDB.git
   cd CSC370-G21-LibraryDB
```
3. Create the database:
```
   sudo mysql -e "CREATE DATABASE IF NOT EXISTS csc370;"
```

4. Run the schema script, then load the Sprint 1 data and the Phase 2 migration:
```
   sudo mysql csc370 < Sprint0_cr_tables.sql
   sudo mysql csc370 < Sprint1_ins_data.sql
   sudo mysql csc370 < Sprint2_upd_tables.sql
   sudo mysql csc370 < Sprint2_ins_data.sql
   sudo mysql csc370 < Sprint2_ins_data_bulk_loan_holds.sql
   sudo mysql csc370 < Sprint3_add_triggers.sql
```

5. Check that it worked. You should see 12 tables (Genre, Item, ItemGenre, ItemType, Location, User, Loan, Hold, LoanHistory, HoldHistory, ItemCollection, ItemTypeCollection,):
```
   sudo mysql csc370 -e "SHOW TABLES;"
```

## Interface Setup

This assumes you already have python and pip installed. You'll need PyQt:
```
   pip install PyQt6
```
and you'll also need mySQL connector:
```
   pip install mysql-connector-python
```
Finally, you'll also need a document named `connection_info.txt` in the python folder. This contains 4 lines: host name, user name, password, database name. For example, if you are using the localhost and root user with no password, and the database is named csc370, your document will look like:
```
localhost
root

csc370
```
Alternatively, you can change the code to use the information directly, by uncommenting the statement in the `__init__` method of the `SQLExecutor` class in the `sql_executor.py` file. 

Finally, from the root folder, run `python python/main.py`.

## AI use
Claude (Anthropic) was used to help update the README to match the schema script and to draft the setup instructions.

**Sprint 1**
- AI was used to create a Python project to parse the JSON data.
- AI was used to create a SQL script to handle stress test conditions.
- AI was used to produce a script based on the FD/normalization tables.

**Sprint 2**
- AI was used to help draft the README updates and the setup and testing instructions.

**Sprint 3**
- AI was used to determine what is needed to fix durability that SQL can’t cover.
- AI was used to create a SQL test script for trigger behaviour.

The team reviewed and tested all AI-generated output.
