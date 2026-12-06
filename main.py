
import os
import sys
import ctypes

# Пути к библиотекам
pyside_path = (
    r"D:\uni\databases\desktop app"
    r"\.venv\Lib\site-packages\PySide6"
)

postgres_path = r"C:\Program Files\PostgreSQL\18\bin"

# Добавляем пути поиска DLL
os.environ["PATH"] = (
    pyside_path
    + os.pathsep
    + postgres_path
    + os.pathsep
    + os.environ["PATH"]
)

pyside_directory = os.add_dll_directory(pyside_path)
postgres_directory = os.add_dll_directory(postgres_path)

# Предварительно загружаем библиотеки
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

# Только после настройки DLL импортируем PySide6
from sqlmanager import DataBaseManager

from PySide6.QtCore import QSize
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QTextEdit,
    QTableView,
    QListWidget
)


class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()

        self.db = db

        container = QWidget()

        self.main_layout = QHBoxLayout()

        self.right_widget = QWidget()
        self.right_layout = QVBoxLayout()

        self.search = QTextEdit()
        self.search.setFixedSize(QSize(800, 100))

        self.table = QTableView()

        self.right_layout.addWidget(self.search)
        self.right_layout.addWidget(self.table)

        self.right_widget.setLayout(self.right_layout)

        self.listWidget = QListWidget()

        self.listWidget.addItems([
            "Базы данных",
            "Таблицы",
            "SQL-запросы",
            "Настройки"
        ])

        self.main_layout.addWidget(self.listWidget)
        self.main_layout.addWidget(self.right_widget)

        container.setLayout(self.main_layout)

        self.setCentralWidget(container)
        self.setMinimumSize(QSize(1024, 600))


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
