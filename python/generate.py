from datetime import date, datetime, timedelta
import random


d = date(2000, 1, 1)

end_date = date(2026, 1, 1)


# print("INSERT INTO Loan (item_id, user_id, location_id, checkout_date, due_date, loan_status) VALUES")
print("INSERT INTO Hold (item_type_id, user_id, location_id, queue_number, hold_created_date, hold_expiry_date, hold_status) VALUES")
while (d < end_date):

    # print(f"\t({random.randint(1, 118)}, {random.randint(1, 3)}, 2, '{d}', '{d + timedelta(weeks=2)}', 'Returned'),")
    
    print(f"\t({random.randint(1, 100)}, {random.randint(1, 3)}, 2, 11, '{d}', '{d + timedelta(weeks=1)}', 'Completed'),")

    d = d + timedelta(weeks=2)