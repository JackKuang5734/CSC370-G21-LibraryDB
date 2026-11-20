from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QGridLayout, QLabel, QVBoxLayout, QWidget

from custom_widgets import ClickableLabel
from sql_executor import LinkableSQLResult, SQLResult


class Table(QWidget):
    def __init__(self):
        super().__init__()

        self.grid_layout = QGridLayout()
        
        grid_container = QFrame()
        grid_container.setObjectName("GridContainer")
        grid_container.setStyleSheet("""
            #GridContainer {
                border: 2px solid #3b82f6;
                border-radius: 6px;
            }
        """)
        grid_container.setLayout(self.grid_layout)
        temp = QVBoxLayout()
        temp.addWidget(grid_container)
        self.setLayout(temp)
        self.setObjectName("table")

    def clear(self):
        for i in reversed(range(self.grid_layout.count())):
            self.grid_layout.itemAt(i).widget().deleteLater()

    def display(self, sql_result : SQLResult, empty_message = None):
        self.clear()


        if isinstance(sql_result, SQLResult):
            for i in range(len(sql_result.header)):
                label = QLabel(str(sql_result.header[i]))
                label.setMaximumHeight(16)
                self.grid_layout.addWidget(label, 0, i)
            
            for col in range(len(sql_result.header)):
                link_function : function = None if len(sql_result.links) <= col else sql_result.links[col]
                for row in range(len(sql_result.rows)):
                    
                    if link_function is not None and sql_result.id_rows[row][col] is not None:
                        label = ClickableLabel(str(sql_result.rows[row][col]))
                        label.setMaximumHeight(16)
                        label.clicked.connect(lambda checked=False, func=link_function, val=sql_result.id_rows[row][col]: func(val))
                    else:
                        label = QLabel(str(sql_result.rows[row][col]))
                        label.setMaximumHeight(16)
                    self.grid_layout.addWidget(label, row + 1, col)

        elif isinstance(sql_result, LinkableSQLResult):
            for i, header in enumerate(sql_result.header):
                label = QLabel(str(header))
                label.setMaximumHeight(16)
                self.grid_layout.addWidget(label, 0, i)
            
            for col, header in enumerate(sql_result.header):
                link_function : function = sql_result.header[header]
                for row in range(len(sql_result.rows)):
                    if link_function is not None and sql_result.id_rows[row][col] is not None:
                        label = ClickableLabel(str(sql_result.rows[row][col]))
                        label.setMaximumHeight(16)
                        label.clicked.connect(lambda checked=False, func=link_function, val=sql_result.id_rows[row][col]: func(val))
                    else:
                        label = QLabel(str(sql_result.rows[row][col]))
                        label.setMaximumHeight(16)
                    self.grid_layout.addWidget(label, row + 1, col)
        
        if empty_message is not None and len(sql_result.rows) == 0:
            label = QLabel(empty_message)
            label.setMaximumHeight(16)
            self.grid_layout.addWidget(label, 1, 0, 1, len(sql_result.header), Qt.AlignmentFlag.AlignCenter)
