from PyQt6.QtCore import QSocketNotifier, Qt
from PyQt6.QtWidgets import QWIDGETSIZE_MAX, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout, QWidget
from PyQt6.uic.objcreator import widgetPluginPath

from data_objects import ItemType, Location, User
from custom_widgets import CollapsableWidget
from table import Table

class LocationScreen(QWidget):
    def __init__(self, main_view):
        super().__init__()

        self.main_view = main_view

        main_layout = QVBoxLayout()

        self.location_name = QLabel("Name")
        self.location_name.setObjectName("title")

        self.location_address = QLabel("Address")
        self.location_address.setObjectName("subtitle")

        self.items_widget = CollapsableWidget("Items (X):")
        self.items_widget.setMaxHeight(300)
        self.items_table = Table()
        items_widget_layout = QVBoxLayout()
        items_widget_layout.addWidget(self.items_table)
        self.items_widget.setContentLayout(items_widget_layout)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area_widget = QWidget()
        scroll_area_layout = QVBoxLayout()
        scroll_area_layout.addWidget(self.location_address)
        scroll_area_layout.addSpacing(16)
        scroll_area_layout.addWidget(self.items_widget)
        scroll_area_layout.addStretch()
        scroll_area_widget.setLayout(scroll_area_layout)
        scroll_area.setWidget(scroll_area_widget)

        main_layout.addWidget(self.location_name)
        main_layout.addWidget(scroll_area)

        self.setLayout(main_layout)
    
    def display_location(self, location : Location):
        self.location_name.setText(location.name)
        
        self.location_address.setText(location.address)

        self.items_widget.setText(f"Items ({len(location.items.rows)})")
        self.items_table.display(location.items, empty_message="There are no items at this location")
        self.items_widget.close()

class ItemTypeScreen(QWidget):
    def __init__(self, main_view):
        super().__init__()

        self.main_view = main_view

        main_layout = QVBoxLayout()

        self.item_title = QLabel("Title")
        self.item_title.setObjectName("title")

        self.item_author = QLabel("Author")

        self.item_release_date = QLabel("Release date")

        self.item_publisher = QLabel("Publisher")

        self.item_type = QLabel("Type")

        self.genres_widget = CollapsableWidget("Genres (X):")
        self.genres_widget.setMaxHeight(300)
        genres_widget_layout = QVBoxLayout()
        self.genres_table = Table()
        genres_widget_layout.addWidget(self.genres_table)
        self.genres_widget.setContentLayout(genres_widget_layout)


        self.collections_widget = CollapsableWidget("Collections (X):")
        self.collections_widget.setMaxHeight(300)
        collections_widget_layout = QVBoxLayout()
        self.collections_table = Table()
        collections_widget_layout.addWidget(self.collections_table)
        self.collections_widget.setContentLayout(collections_widget_layout)


        self.holds_widget = CollapsableWidget("Holds (X):")
        self.holds_widget.setMaxHeight(300)
        holds_widgets_layout = QVBoxLayout()
        self.holds_table = Table()
        holds_widgets_layout.addWidget(self.holds_table)
        self.holds_widget.setContentLayout(holds_widgets_layout)


        self.copies_widget = CollapsableWidget("Copies (X):")
        self.copies_widget.setMaxHeight(300)
        copies_layout = QVBoxLayout()
        self.copies_table = Table()
        copies_layout.addWidget(self.copies_table)
        self.copies_widget.setContentLayout(copies_layout)


        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area_layout = QVBoxLayout()
        scroll_area_layout.addWidget(self.item_author)
        scroll_area_layout.addWidget(self.item_release_date)
        scroll_area_layout.addWidget(self.item_publisher)
        scroll_area_layout.addWidget(self.item_type)
        scroll_area_layout.addSpacing(16)
        scroll_area_layout.addWidget(self.genres_widget)
        scroll_area_layout.addWidget(self.collections_widget)
        scroll_area_layout.addWidget(self.holds_widget)
        scroll_area_layout.addWidget(self.copies_widget)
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

        self.genres_widget.setText(f"Genres ({len(item_type.genres.rows)}):")
        self.genres_table.display(item_type.genres, empty_message="This item has no genres")
        self.genres_widget.close()

        self.collections_widget.setText(f"Collections ({len(item_type.collections.rows)}):")
        self.collections_table.display(item_type.collections, empty_message="This item isn't in any collections")
        self.collections_widget.close()

        self.holds_widget.setText(f"Holds ({len(item_type.holds.rows)}):")
        self.holds_table.display(item_type.holds, empty_message="This item has no holds")
        self.holds_widget.close()

        self.copies_widget.setText(f"Copies ({len(item_type.copies.rows)}):")
        self.copies_table.display(item_type.copies, empty_message="This item has no copies")
        self.copies_widget.close()

class UserScreen(QWidget):
    def __init__(self, main_view):
        super().__init__()

        self.main_view = main_view

        main_layout = QVBoxLayout()
        
        self.user_name_label = QLabel("User Name")
        self.user_name_label.setObjectName("title")

        self.user_email_label = QLabel("User Email")
        self.user_email_label.setObjectName("subtitle")

        self.user_status_label = QLabel("User Status")

        self.current_loans_widget = CollapsableWidget("Current Loans (X):")
        self.current_loans_widget.setMaxHeight(300)
        current_loans_layout = QVBoxLayout()
        self.current_loans_table = Table()
        current_loans_layout.addWidget(self.current_loans_table)
        self.current_loans_widget.setContentLayout(current_loans_layout)

        self.current_holds_widget = CollapsableWidget("Current Holds (X):")
        self.current_holds_widget.setMaxHeight(300)
        current_holds_layout = QVBoxLayout()
        self.current_holds_table = Table()
        current_holds_layout.addWidget(self.current_holds_table)
        self.current_holds_widget.setContentLayout(current_holds_layout)

        self.past_loans_widget = CollapsableWidget("Loan History (X):")
        self.past_loans_widget.setMaxHeight(300)
        past_loans_layout = QVBoxLayout()
        self.past_loans_table = Table()
        past_loans_layout.addWidget(self.past_loans_table)
        self.past_loans_widget.setContentLayout(past_loans_layout)

        self.past_holds_widget = CollapsableWidget("Hold History (X):")
        self.past_holds_widget.setMaxHeight(300)
        past_holds_layout = QVBoxLayout()
        self.past_holds_table = Table()
        past_holds_layout.addWidget(self.past_holds_table)
        self.past_holds_widget.setContentLayout(past_holds_layout)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area_layout = QVBoxLayout()
        scroll_area_layout.addWidget(self.user_email_label)
        scroll_area_layout.addWidget(self.user_status_label)
        scroll_area_layout.addSpacing(16)
        scroll_area_layout.addWidget(self.current_loans_widget)
        scroll_area_layout.addWidget(self.current_holds_widget)
        scroll_area_layout.addWidget(self.past_loans_widget)
        scroll_area_layout.addWidget(self.past_holds_widget)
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

        self.current_loans_widget.setText(f"Current Loans ({len(user.current_loans.rows)}):")
        self.current_loans_table.display(user.current_loans, empty_message="There are no current loans")
        self.current_loans_widget.close()
        
        self.current_holds_widget.setText(f"Current Holds ({len(user.current_holds.rows)}):")
        self.current_holds_table.display(user.current_holds, empty_message="There are no current holds")
        self.current_holds_widget.close()

        self.past_loans_widget.setText(f"Loan History ({len(user.past_loans.rows)}):")
        self.past_loans_table.display(user.past_loans, empty_message="There are no loans")
        self.past_loans_widget.close()

        self.past_holds_widget.setText(f"Hold History ({len(user.past_holds.rows)}):")
        self.past_holds_table.display(user.past_holds, empty_message="There are no holds")
        self.past_holds_widget.close()


        


class SearchScreen(QWidget):

    def __init__(self, main_view):
        super().__init__()

        self.main_view = main_view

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