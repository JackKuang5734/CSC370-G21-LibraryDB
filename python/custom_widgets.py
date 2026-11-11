from PyQt6 import QtCore
from PyQt6.QtWidgets import QLabel, QScrollArea, QSizePolicy, QVBoxLayout, QWidget


class ClickableLabel(QLabel):
    clicked = QtCore.pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
    
    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self.clicked.emit()


class CollapsableWidget(QWidget):
    def __init__(self, title="", parent=None):
        super().__init__(parent)

        self.toggle = ClickableLabel(title)
        self.toggle.clicked.connect(self.on_clicked)
        self.toggle.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)

        self.content = QScrollArea()
        self.content.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.content.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.content.setMaximumHeight(0)
        self.content.setMinimumHeight(0)

        self.animation = QtCore.QPropertyAnimation(self.content, b"maximumHeight")
        self.animation.setDuration(250)
        self.animation.setEasingCurve(QtCore.QEasingCurve.Type.InOutQuart)

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.toggle)
        main_layout.addWidget(self.content)
        
        self.is_open = False
        self.close()
    
    def open(self):
        self.content.setMaximumHeight(self.content.widget().sizeHint().height())

    def close(self):
        self.content.setMaximumHeight(0)


    def on_clicked(self):
        self.is_open = not self.is_open
        if self.is_open:
            self.open()
        else:
            self.close()

        # content_height = self.content.widget().sizeHint().height()

        # self.animation.stop()
        # self.animation.setStartValue(self.content.maximumHeight())
        # self.animation.setEndValue(0 if self.is_open else content_height)
        # self.animation.start()
    
    def set_text(self, text):
        self.toggle.setText(text)

    def set_content_layout(self, layout):
        widget = QWidget()
        widget.setLayout(layout)
        self.content.setWidget(widget)
        self.content.setWidgetResizable(True)