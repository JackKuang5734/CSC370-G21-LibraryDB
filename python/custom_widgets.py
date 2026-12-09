from PyQt6 import QtCore
from PyQt6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout, QWidget

from sql_executor import LinkableSQLResult, SQLResult

class Table(QWidget):
    def __init__(self):
        super().__init__()

        self.grid_layout = QGridLayout()
        
        grid_container = QFrame()
        grid_container.setObjectName("GridContainer")
        # grid_container.setStyleSheet("""
        #     #GridContainer {
        #         border: 2px solid #3b82f6;
        #         border-radius: 6px;
        #     }
        # """)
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
            self.grid_layout.addWidget(label, 1, 0, 1, len(sql_result.header), QtCore.Qt.AlignmentFlag.AlignCenter)


class ClickableLabel(QLabel):
    clicked = QtCore.pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
    
    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self.clicked.emit()


class CollapsableWidget(QWidget):
    def __init__(self):
        super().__init__()

        self.toggle = QWidget()

        self.content = QScrollArea()
        self.content.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        self.content.setMaximumHeight(0)
        self.content.setMinimumHeight(0)

        # self.animation = QtCore.QPropertyAnimation(self.content, b"maximumHeight")
        # self.animation.setDuration(250)
        # self.animation.setEasingCurve(QtCore.QEasingCurve.Type.InOutQuart)

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        main_layout.addWidget(self.toggle)
        main_layout.addWidget(self.content)

        self.max_height = None
        
        self.setContentLayout(QVBoxLayout())

        self.closeWidget()

    def setToggleLayout(self, layout):
        self.toggle.setLayout(layout)

    def setContentLayout(self, layout):
        widget = QWidget()
        widget.setLayout(layout)
        self.content.setWidget(widget)
        self.content.setWidgetResizable(True)

    def onClicked(self):
        if self.is_open:
            self.closeWidget()
        else:
            self.openWidget()

        # content_height = self.content.widget().sizeHint().height()

        # self.animation.stop()
        # self.animation.setStartValue(self.content.maximumHeight())
        # self.animation.setEndValue(0 if self.is_open else content_height)
        # self.animation.start()

    def openWidget(self):
        self.is_open = True
        preferred_height = self.content.widget().sizeHint().height()
        if self.max_height is None:
            self.content.setMaximumHeight(preferred_height)
            self.content.setMinimumHeight(preferred_height)
        else:
            if preferred_height < self.max_height:
                self.content.setMaximumHeight(preferred_height)
                self.content.setMinimumHeight(preferred_height)
            else:
                self.content.setMaximumHeight(self.max_height)
                self.content.setMinimumHeight(self.max_height)

    def closeWidget(self):
        self.is_open = False
        self.content.setMaximumHeight(0)
        self.content.setMinimumHeight(0)

    def setMaxHeight(self, height):
        self.max_height = height
    

class CollapsableLabelledWidget(CollapsableWidget):
    def __init__(self, title=""):
        super().__init__()

        # Setup toggle
        toggle_widget_layout = QVBoxLayout()
        self.toggle_button = ClickableLabel(title)
        self.toggle_button.clicked.connect(self.onClicked)
        toggle_widget_layout.addWidget(self.toggle_button)
        self.setToggleLayout(toggle_widget_layout)

        # Leave content alone

    def setText(self, text):
        self.toggle_button.setText(text)

class CollapsableTable(CollapsableWidget):
    def __init__(self, screen, title="", empty_message=None):
        super().__init__()

        self.parent_screen = screen
        self.raw_title = title
        self.empty_message = empty_message
        self.current_results = None

        # Setup toggle
        toggle_widget_layout = QHBoxLayout()
        self.toggle_button = ClickableLabel(title)
        self.toggle_button.clicked.connect(self.onClicked)
        open_button = QPushButton("Open")
        open_button.clicked.connect(self.open_button_clicked)
        toggle_widget_layout.addWidget(self.toggle_button)
        toggle_widget_layout.addStretch()
        toggle_widget_layout.addWidget(open_button)
        self.setToggleLayout(toggle_widget_layout)

        # Setup content 
        self.setMaxHeight(300)
        self.table = Table()
        main_layout = QVBoxLayout()
        main_layout.addWidget(self.table)
        self.setContentLayout(main_layout)

    def setText(self, text):
        self.toggle_button.setText(text)

    def display_results(self, sql_results):
        self.current_results = sql_results
        self.setText(self.raw_title.replace("{count}", str(len(sql_results.rows))))
        self.table.display(sql_results, empty_message=self.empty_message)
        self.closeWidget()

    def open_button_clicked(self):
        self.parent_screen.open_sub_table(self.current_results, self.empty_message)


