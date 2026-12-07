
import os
import sys
import ctypes

pyside_path = (
    r"D:\uni\databases\desktop app"
    r"\.venv\Lib\site-packages\PySide6"
)

postgres_path = r"C:\Program Files\PostgreSQL\18\bin"

os.environ["PATH"] = (
    pyside_path
    + os.pathsep
    + postgres_path
    + os.pathsep
    + os.environ["PATH"]
)

pyside_directory = os.add_dll_directory(pyside_path)
postgres_directory = os.add_dll_directory(postgres_path)

libpq = ctypes.WinDLL(
    os.path.join(postgres_path, "libpq.dll")
)

qpsql_plugin = ctypes.WinDLL(
    os.path.join(
        pyside_path,
        "plugins",
        "sqldrivers",
        "qsqlpsql.dll"
    )
)

from sqlmanager import DataBaseManager
from PySide6.QtSql import QSqlRelationalTableModel
from PySide6.QtCore import QSize
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QTextEdit,
    QTableView,
    QListWidget,
    QLabel
)


class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()

        self.db = db

        container = QWidget()

        self.main_layout = QHBoxLayout()

        self.right_widget = QWidget()
        self.right_layout = QVBoxLayout()
        self.left_widget = QWidget()
        self.left_layout = QVBoxLayout()

        self.search = QTextEdit()
        self.search.setFixedSize(QSize(800, 100))

        self.table = QTableView()

        self.right_layout.addWidget(self.search)
        self.right_layout.addWidget(self.table)

        self.right_widget.setLayout(self.right_layout)

        self.listWidget = QListWidget()

        self.listWidget.addItems([
            "SQL-запросы",
            "Управление таблицами"
        ])

        self.tables_label = QLabel('Таблицы в базе данных')
        self.table_list = QListWidget()

        tables = self.db.get_tables()
        if tables is None: self.tables_label.setText('ошибка загрузки таблиц')
        elif not tables: self.tables_label.setText('ошибка загрузки таблиц')
        else: self.table_list.addItems(tables)

        self.table_list.itemClicked.connect(lambda item: self.load_table(item.text()))


        self.left_layout.addWidget(self.listWidget)
        self.left_layout.addWidget(self.tables_label)
        self.left_layout.addWidget(self.table_list)

        self.left_widget.setLayout(self.left_layout)

        self.main_layout.addWidget(self.left_widget)
        self.main_layout.addWidget(self.right_widget)

        container.setLayout(self.main_layout)

        self.setCentralWidget(container)
        self.setMinimumSize(QSize(1024, 600))

    def load_table(self, table_name):
        self.model = QSqlRelationalTableModel(self, self.db.db)
        self.model.setTable(table_name)
        self.model.select()
        self.table.setModel(self.model)


def main():
    app = QApplication(sys.argv)

    db = DataBaseManager()

    if not db.connect():
        return

    window = MainWindow(db)
    window.show()

    exit_code = app.exec()

    db.close()

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
