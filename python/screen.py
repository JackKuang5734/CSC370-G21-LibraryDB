from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget
from PyQt6.uic.objcreator import widgetPluginPath

from data_objects import ItemType, User
from custom_widgets import CollapsableWidget
from table import Table


class ItemInfomationScreen(QWidget):

    def __init__(self, main_view):
        super().__init__()
        
        self.main_view = main_view

        self.setLayout(QVBoxLayout())

        self.label = QLabel()
        self.layout().addWidget(self.label)


    def display_item(self, item_type : ItemType):
        self.label.setText(f"""{item_type.title}
By: {item_type.author}
Published by: {item_type.publisher}
Date: {item_type.release_date}
Type: {item_type.type}
Genres: {", ".join(item_type.genres)}
""")
        
class UserScreen(QWidget):
    def __init__(self, main_view):
        super().__init__()

        self.main_view = main_view

        main_layout = QVBoxLayout()
        
        self.user_name_label = QLabel("User Name")
        font = self.user_name_label.font()
        font.setPointSize(24)
        self.user_name_label.setFont(font)

        self.user_email_label = QLabel("User Email")
        font = self.user_email_label.font()
        font.setPointSize(12)
        self.user_email_label.setFont(font)

        self.user_status_label = QLabel("User Status")

        self.current_loans_widget = CollapsableWidget("Current Loans (X):")
        current_loans_layout = QVBoxLayout()
        self.loan_table = Table()
        current_loans_layout.addWidget(self.loan_table)
        self.current_loans_widget.set_content_layout(current_loans_layout)

        self.current_holds_widget = CollapsableWidget("Current Holds (X):")
        current_holds_layout = QVBoxLayout()
        self.hold_table = Table()
        current_holds_layout.addWidget(self.hold_table)
        self.current_holds_widget.set_content_layout(current_holds_layout)
        
        main_layout.addWidget(self.user_name_label)
        main_layout.addWidget(self.user_email_label)
        main_layout.addWidget(self.user_status_label)
        main_layout.addWidget(self.current_loans_widget)
        main_layout.addWidget(self.current_holds_widget)

        main_layout.addStretch()

        self.setLayout(main_layout)


    def display_user(self, user : User):
        self.user_name_label.setText(user.user_name)
        self.user_email_label.setText(user.user_email)
        self.user_status_label.setText(user.user_status)

        self.current_loans_widget.set_text(f"Current Loans ({len(user.current_loans.rows)}):")
        self.loan_table.display(user.current_loans)
        if len(user.current_loans.rows) == 0:
            self.loan_table.grid.addWidget(
                QLabel("No current loans"), 
                1, 0, 2, len(user.current_loans.header), 
                Qt.AlignmentFlag.AlignCenter
            )
        
        self.current_holds_widget.set_text(f"Current Holds ({len(user.current_holds.rows)}):")
        self.hold_table.display(user.current_holds)
        if len(user.current_holds.rows) == 0:
            self.hold_table.grid.addWidget(
                QLabel("No current holds"),
                1, 0, 2, len(user.current_holds.header),
                Qt.AlignmentFlag.AlignCenter
            )
        


class SearchScreen(QWidget):

    def __init__(self, main_view):
        super().__init__()

        self.main_view = main_view

        self.setLayout(QVBoxLayout())

        self.search_bar = QWidget()
        self.search_bar.setLayout(QHBoxLayout())
        
        self.search_text = QLineEdit()
        self.search_text.setMaximumHeight(16)
        self.search_text.returnPressed.connect(self.search)
        self.search_button = QPushButton("Search")
        self.search_button.clicked.connect(self.search)
        self.search_button.setMaximumHeight(32)

        self.search_bar.layout().addWidget(self.search_text)
        self.search_bar.layout().addWidget(self.search_button)

        self.layout().addWidget(self.search_bar)
        
        self.table = Table()

        self.layout().addWidget(self.table)

    def set_on_search(self, search_function):
        self.search_function = search_function

    def search(self):
        self.search_function(self.search_text.text())
    
    def clear(self):
        self.search_function = None
        self.search_text.setText("")
        self.table.clear()