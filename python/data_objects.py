

class Location:
    def __init__(self, name : str, address : str, items, most_held_items):
        self.name = name
        self.address = address
        self.items = items
        self.most_held_items = most_held_items

class ItemType:
    def __init__(self, title : str, author : str, publisher : str, type : str, release_date : str, genres, collections, holds, copies):
        self.title = title
        self.author = author
        self.publisher = publisher
        self.type = type
        self.release_date = release_date
        self.genres = genres
        self.collections = collections
        self.holds = holds
        self.copies = copies


class User:
    def __init__(self, user_name : str, user_email : str, user_status : str, current_loans, current_holds, past_loans, past_holds):
        self.user_name : str = user_name
        self.user_email : str = user_email
        self.user_status : str = user_status
        self.current_loans = current_loans
        self.current_holds = current_holds
        self.past_loans = past_loans
        self.past_holds = past_holds
    
    def __setitem__(self, index, value):
        self.current_loans[index] = value
        self.current_holds[index] = value
        self.past_loans[index] = value
        self.past_holds[index] = value
