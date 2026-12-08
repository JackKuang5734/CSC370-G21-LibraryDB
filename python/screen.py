from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea, QVBoxLayout, QWidget

from data_objects import ItemType, Location, User
from custom_widgets import CollapsableTable, Table

class Screen(QWidget):
    def __init__(self, main_view):
        super().__init__()

        self.main_view = main_view
    
    def open_sub_table(self, sql_result, empty_message=""):
        pass

class LocationScreen(Screen):
    def __init__(self, main_view):
        super().__init__(main_view)

        main_layout = QVBoxLayout()

        self.location_name = QLabel("Name")
        self.location_name.setObjectName("title")

        self.location_address = QLabel("Address")
        self.location_address.setObjectName("subtitle")

        self.items_table = CollapsableTable(self, title="Items ({count}):", empty_message="There are no items at this location")

        self.most_held_items_table = CollapsableTable(self, title="Most Held Items ({count}):", empty_message="There are no items with more than 10 holds at this location")

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area_widget = QWidget()
        scroll_area_layout = QVBoxLayout()
        scroll_area_layout.addWidget(self.location_address)
        scroll_area_layout.addSpacing(16)
        scroll_area_layout.addWidget(self.items_table)
        scroll_area_layout.addWidget(self.most_held_items_table)
        scroll_area_layout.addStretch()
        scroll_area_widget.setLayout(scroll_area_layout)
        scroll_area.setWidget(scroll_area_widget)

        main_layout.addWidget(self.location_name)
        main_layout.addWidget(scroll_area)

        self.setLayout(main_layout)
    
    def display_location(self, location : Location):
        self.location_name.setText(location.name)
        
        self.location_address.setText(location.address)

        self.items_table.display_results(location.items)
    
        self.most_held_items_table.display_results(location.most_held_items)

    def open_sub_table(self, sql_result, empty_message=""):
        self.main_view.open_sub_table(self, self.main_view.__class__.LOCATION, sql_result, empty_message)

class ItemTypeScreen(Screen):
    def __init__(self, main_view):
        super().__init__(main_view)

        main_layout = QVBoxLayout()

        self.item_title = QLabel("Title")
        self.item_title.setObjectName("title")

        self.item_author = QLabel("Author")

        self.item_release_date = QLabel("Release date")

        self.item_publisher = QLabel("Publisher")

        self.item_type = QLabel("Type")

        self.genres_table = CollapsableTable(self, title="Genres ({count}):", empty_message="This item has no genres")
        self.collections_table = CollapsableTable(self, title="Collections ({count}):", empty_message="This item isn't in any collections")
        self.holds_table = CollapsableTable(self, title="Holds ({count}):", empty_message="This item has no holds")
        self.copies_table = CollapsableTable(self, title="Copies ({count}):", empty_message="This item has no copies")

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area_layout = QVBoxLayout()
        scroll_area_layout.addWidget(self.item_author)
        scroll_area_layout.addWidget(self.item_release_date)
        scroll_area_layout.addWidget(self.item_publisher)
        scroll_area_layout.addWidget(self.item_type)
        scroll_area_layout.addSpacing(16)
        scroll_area_layout.addWidget(self.genres_table)
        scroll_area_layout.addWidget(self.collections_table)
        scroll_area_layout.addWidget(self.holds_table)
        scroll_area_layout.addWidget(self.copies_table)
        scroll_area_layout.addStretch()
        scroll_area_widget = QWidget()
        scroll_area_widget.setLayout(scroll_area_layout)
        scroll_area.setWidget(scroll_area_widget)

        main_layout.addWidget(self.item_title)
        main_layout.addWidget(scroll_area)

        self.setLayout(main_layout)

    def display_item_type(self, item_type : ItemType):
        self.item_title.setText(item_type.title)
        self.item_author.setText(f"Author: {item_type.author}")
        self.item_publisher.setText(f"Publisher: {item_type.publisher}")
        self.item_type.setText(f"Format: {item_type.type}")
        self.item_release_date.setText(f"Release date: {item_type.release_date.strftime('%Y-%m-%d')}")

        self.genres_table.display_results(item_type.genres)
        self.collections_table.display_results(item_type.collections)
        self.holds_table.display_results(item_type.holds)
        self.copies_table.display_results(item_type.copies)
    
    def open_sub_table(self, sql_result, empty_message=""):
        self.main_view.open_sub_table(self, self.main_view.__class__.ITEM_DETAILS, sql_result, empty_message)


class UserScreen(Screen):
    def __init__(self, main_view):
        super().__init__(main_view)

        main_layout = QVBoxLayout()
        
        self.user_name_label = QLabel("User Name")
        self.user_name_label.setObjectName("title")

        self.user_email_label = QLabel("User Email")
        self.user_email_label.setObjectName("subtitle")

        self.user_status_label = QLabel("User Status")

        self.current_loans_table = CollapsableTable(self, title="Current Loans ({count}):", empty_message="There are no current loans")
        self.current_holds_table = CollapsableTable(self, title="Current Holds ({count}):", empty_message="There are no current holds")
        self.past_loans_table = CollapsableTable(self, title="Loan History ({count}):", empty_message="There are no loans")
        self.past_holds_table = CollapsableTable(self, title="Hold History ({count}):", empty_message="There are no holds")

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area_layout = QVBoxLayout()
        scroll_area_layout.addWidget(self.user_email_label)
        scroll_area_layout.addWidget(self.user_status_label)
        scroll_area_layout.addSpacing(16)
        scroll_area_layout.addWidget(self.current_loans_table)
        scroll_area_layout.addWidget(self.current_holds_table)
        scroll_area_layout.addWidget(self.past_loans_table)
        scroll_area_layout.addWidget(self.past_holds_table)
        scroll_area_layout.addStretch()
        temp = QWidget()
        temp.setLayout(scroll_area_layout)
        scroll_area.setWidget(temp)

        main_layout.addWidget(self.user_name_label)
        main_layout.addWidget(scroll_area)

        self.setLayout(main_layout)


    def display_user(self, user : User):
        self.user_name_label.setText(user.user_name)
        self.user_email_label.setText(user.user_email)
        self.user_status_label.setText(user.user_status)

        self.current_loans_table.display_results(user.current_loans)
        self.current_holds_table.display_results(user.current_holds)
        self.past_loans_table.display_results(user.past_loans)
        self.past_holds_table.display_results(user.past_holds)


    def open_sub_table(self, sql_result, empty_message=""):
        self.main_view.open_sub_table(self, self.main_view.__class__.USER, sql_result, empty_message)


class SearchScreen(Screen):

    def __init__(self, main_view):
        super().__init__(main_view)

        main_layout = QVBoxLayout()

        self.search_bar = QWidget()
        search_bar_layout = QHBoxLayout()
        
        self.search_text = QLineEdit()
        self.search_text.setMaximumHeight(16)
        self.search_text.returnPressed.connect(self.search)
        self.search_button = QPushButton("Search")
        self.search_button.clicked.connect(self.search)
        self.search_button.setMaximumHeight(32)

        search_bar_layout.addWidget(self.search_text)
        search_bar_layout.addWidget(self.search_button)
        self.search_bar.setLayout(search_bar_layout)

        main_layout.addWidget(self.search_bar)
        
        results_widget = QScrollArea()
        self.table = Table()
        results_widget.setWidget(self.table)
        results_widget.setWidgetResizable(True)

        main_layout.addWidget(results_widget)

        self.setLayout(main_layout)

    def set_on_search(self, search_function):
        self.search_function = search_function

    def search(self):
        self.search_function(self.search_text.text())
    
    def clear(self):
        self.search_function = None
        self.search_text.setText("")
        self.table.clear()