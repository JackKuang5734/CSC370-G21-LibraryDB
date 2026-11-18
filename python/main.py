import sys
from PyQt6 import QtWidgets
from view import MainView
from sql_executor import SQLExecutor

if __name__ == "__main__":
    app = QtWidgets.QApplication([])
    app.setStyleSheet("""

QLabel#title {
    font-size: 24px;
}

QLabel#subtitle {
    font-size: 12px;
}

""")

    sql = SQLExecutor()
    widget = MainView(sql)
    widget.resize(800, 600)
    widget.show()
    
    sys.exit(app.exec())