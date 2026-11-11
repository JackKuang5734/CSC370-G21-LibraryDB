
class ItemType:
    def __init__(self, title, author, publisher, type, release_date, genres):
        self.title = title
        self.author = author
        self.publisher = publisher
        self.type = type
        self.release_date = release_date
        self.genres = genres


class User:
    def __init__(self, user_name : str, user_email : str, user_status : str, current_loans, current_holds, loan_history, hold_history):
        self.user_name : str = user_name
        self.user_email : str = user_email
        self.user_status : str = user_status
        self.current_loans = current_loans
        self.current_holds = current_holds
        self.loan_history = loan_history
        self.hold_history = hold_history