from menu import Menu
from PyQt6.QtWidgets import QScrollArea, QStackedWidget, QVBoxLayout, QWidget
from data_objects import ItemType, Location
from custom_widgets import Table
from screen import ItemTypeScreen, LocationScreen, SearchScreen, UserScreen
from sql_executor import SQLExecutor, SQLResult


class MainView(QWidget):


    GENERAL_DATA = 0
    LOCATION = 1
    ITEM_DETAILS = 2
    SEARCH = 3
    USER = 4

    def __init__(self, sql : SQLExecutor):
        super().__init__()

        self.sql : SQLExecutor = sql

        self.setLayout(QVBoxLayout())

        self.main_menu = Menu()
        self.main_menu.add_button("Back", self.back)
        self.main_menu.add_button("Users", self.display_users)
        self.main_menu.add_button("Browse Location Items", self.display_items_at_location)
        self.main_menu.add_button("Most Loaned Items", self.display_most_loaned_items)
        self.main_menu.add_button("Least Loaned Items", self.display_least_loaned_items)
        self.main_menu.add_button("Most Held Items", self.display_most_held_items)
        self.main_menu.add_button("Least Held Items", self.display_least_held_items)
        self.main_menu.add_button("Popular Genres", self.display_popular_genres)

        self.main_menu.add_button("Item Loans", self.display_item_loan_history)
        self.main_menu.add_button("Item Holds", self.display_item_hold_history)
        self.main_menu.add_button("User Loans", self.display_user_loan_history)
        self.main_menu.add_button("User Holds", self.display_user_hold_history)

        self.stacked_widget = QStackedWidget()


        table_scroll_area = QScrollArea()
        self.table : Table = Table()
        table_scroll_area.setWidget(self.table)
        table_scroll_area.setWidgetResizable(True)

        self.location_screen = LocationScreen(self)

        self.item_type_screen = ItemTypeScreen(self)
        
        self.search_screen : SearchScreen = SearchScreen(self)
        
        self.user_screen : UserScreen = UserScreen(self)


        self.layout().addWidget(self.main_menu)
        self.layout().addWidget(self.stacked_widget)

        self.stacked_widget.insertWidget(self.__class__.GENERAL_DATA, table_scroll_area)
        self.stacked_widget.insertWidget(self.__class__.LOCATION, self.location_screen)
        self.stacked_widget.insertWidget(self.__class__.ITEM_DETAILS, self.item_type_screen)
        self.stacked_widget.insertWidget(self.__class__.SEARCH, self.search_screen)
        self.stacked_widget.insertWidget(self.__class__.USER, self.user_screen)

        self.stacked_widget.setCurrentIndex(self.__class__.GENERAL_DATA)
        # self.stacked_widget.setCurrentIndex(self.__class__.ITEM_DETAILS)

        self.history = []

    
    def display_users(self):
        result = self.sql.get_users()
        result["Username"] = self.display_user
        self.display_general_data(result)

    def display_holds(self):
        self.display_general_data(self.sql.get_holds())
    
    def display_loans(self):
        self.display_general_data(self.sql.get_loans())
    
    def display_items(self):
        self.display_general_data(self.sql.get_items())
    
    def display_location_items(self):
        result = self.sql.get_items_from_location(2)
        result.link_columns((self.display_item_type,))
        self.display_general_data(result)
    
    def display_item_types(self):
        self.display_general_data(self.sql.get_item_types())
    
    def display_locations(self):
        self.display_general_data(self.sql.get_locations())

    def display_genres(self):
        self.display_general_data(self.sql.get_genres())
    
    def display_popular_genres(self):
        self.display_general_data(self.sql.get_popular_genres())

    def display_most_loaned_items(self):
        self.display_general_data(self.sql.get_most_loaned_items())

    def display_least_loaned_items(self):
        self.display_general_data(self.sql.get_least_loaned_items())
    
    def display_most_held_items(self):
        self.display_general_data(self.sql.get_most_held_items())

    def display_least_held_items(self):
        self.display_general_data(self.sql.get_least_held_items())
        
    def display_items_at_location(self):
        self.display_search()
        self.search_screen.set_on_search(lambda id: self.search_screen.table.display(self.sql.get_items_from_location(str(id))))

    def display_item_loan_history(self):
        self.display_search()
        self.search_screen.set_on_search(lambda id: self.search_screen.table.display(self.sql.get_item_loan_history(str(id))))

    def display_item_hold_history(self):
        self.display_search()
        self.search_screen.set_on_search(lambda id: self.search_screen.table.display(self.sql.get_item_hold_history(str(id))))

    def display_user_loan_history(self):
        self.display_search()
        self.search_screen.set_on_search(lambda id: self.search_screen.table.display(self.sql.get_user_loan_history(str(id))))

    def display_user_hold_history(self):
        self.display_search()
        self.search_screen.set_on_search(lambda id: self.search_screen.table.display(self.sql.get_user_hold_history(str(id))))

    def display_user_holds(self):
        self.display_search()
        self.search_screen.set_on_search(lambda id: self.search_screen.table.display(self.sql.get_user_holds(id)))


    def back(self):
        if len(self.history) == 0:
            return
        self.history.pop()
        if len(self.history) == 0:
            return
        current = self.history.pop()
        current[0](current[1])

    def display_location(self, location_id):
        self.history.append((self.display_location, location_id))
        location_info : Location = self.sql.get_location_info(str(location_id))
        
        # Links:
        location_info.items["Title"] = self.display_item_type
        
        self.location_screen.display_location(location_info)
        self.stacked_widget.setCurrentIndex(self.__class__.LOCATION)

    def display_item_type(self, item_type_id):
        self.history.append((self.display_item_type, item_type_id))
        item_type_info : ItemType = self.sql.get_item_type_info(str(item_type_id))
        
        # Links:
        # item_type_info.genres["Genre"] = TODO
        # item_type_info.collections["Collection"] = TODO
        item_type_info.holds["User"] = self.display_user
        item_type_info.holds["Location"] = self.display_location
        item_type_info.copies["Location"] = self.display_location
        
        self.item_type_screen.display_item_type(item_type_info)
        self.stacked_widget.setCurrentIndex(self.__class__.ITEM_DETAILS)

    def display_user(self, user_id):
        self.history.append((self.display_user, user_id))
        user_info = self.sql.get_user_info(user_id)
        
        # Links
        user_info["Location"] = self.display_location
        # TODO: Should loans link to something on Item Title?
        user_info.current_holds["Item Title"] = self.display_item_type
        user_info.past_holds["Item Title"] = self.display_item_type
        
        self.user_screen.display_user(user_info)
        self.stacked_widget.setCurrentIndex(self.__class__.USER)

    def display_general_data(self, sql_result : SQLResult|None = None):
        self.history.append((self.display_general_data, sql_result))
        if sql_result is not None:
            self.table.display(sql_result)
        else:
            self.table.clear()
        self.stacked_widget.setCurrentIndex(self.__class__.GENERAL_DATA)
    
    def display_search(self):
        self.search_screen.clear()
        self.stacked_widget.setCurrentIndex(self.__class__.SEARCH)

        # Close the sql connection when the window is closed
    def closeEvent(self, event):
        print("Closing...")
        self.sql.close()
        event.accept()
