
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
from add_record import AddRecordDialog
from PySide6.QtSql import (
    QSqlRelationalTableModel,
    QSqlRelation,
    QSqlRelationalDelegate,
    QSqlTableModel,
    QSqlQuery,
    QSqlQueryModel
)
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
    QLabel,
    QPushButton,
    QAbstractItemView,
    QMessageBox,
    QStackedWidget
)


class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()

        self.db = db

        container = QWidget()
        self.table = QTableView()

        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        

        self.main_layout = QHBoxLayout()

        self.right_widget = QWidget()
        self.right_layout = QVBoxLayout()
        self.left_widget = QWidget()
        self.left_layout = QVBoxLayout()
        self.buttons_layout = QHBoxLayout()

        # Контейнер страниц
        self.pages = QStackedWidget()

        # -------------------------
        # Страница управления таблицами
        # -------------------------

        self.table_page = QWidget()
        self.table_page_layout = QVBoxLayout()

        self.table = QTableView()

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        # Кнопки управления таблицей
        self.buttons_layout = QHBoxLayout()

        self.add_button = QPushButton("Добавить")
        self.delete_button = QPushButton("Удалить")
        self.save_button = QPushButton("Сохранить")
        self.cancel_button = QPushButton("Отменить")

        self.buttons_layout.addWidget(self.add_button)
        self.buttons_layout.addWidget(self.delete_button)
        self.buttons_layout.addWidget(self.save_button)
        self.buttons_layout.addWidget(self.cancel_button)

        self.table_page_layout.addLayout(self.buttons_layout)
        self.table_page_layout.addWidget(self.table)

        self.table_page.setLayout(self.table_page_layout)

        # -------------------------
        # Страница SQL-запросов
        # -------------------------

        self.sql_page = QWidget()
        self.sql_layout = QVBoxLayout()

        self.sql_label = QLabel("Введите SQL-запрос:")

        self.sql_editor = QTextEdit()
        self.sql_editor.setPlaceholderText(
            "Например:\nSELECT * FROM public.assistants;"
        )

        self.execute_button = QPushButton("Выполнить")

        self.result_label = QLabel("Результат выполнения:")

        self.result_table = QTableView()

        self.sql_layout.addWidget(self.sql_label)
        self.sql_layout.addWidget(self.sql_editor)
        self.sql_layout.addWidget(self.execute_button)
        self.sql_layout.addWidget(self.result_label)
        self.sql_layout.addWidget(self.result_table)

        self.sql_page.setLayout(self.sql_layout)

        # -------------------------
        # Добавляем страницы
        # -------------------------

        self.pages.addWidget(self.sql_page)
        self.pages.addWidget(self.table_page)

        self.right_layout.addWidget(self.pages)

        self.right_widget.setLayout(self.right_layout)

        self.save_button.clicked.connect(self.save_changes)
        self.cancel_button.clicked.connect(self.cancel_changes)
        self.add_button.clicked.connect(self.open_add_dialog)
        self.delete_button.clicked.connect(self.delete_selected_record)
        self.execute_button.clicked.connect(self.execute_sql)

        self.right_widget.setLayout(self.right_layout)

        self.listWidget = QListWidget()

        self.listWidget.addItems([
            "SQL-запросы",
            "Управление таблицами"
        ])

        self.listWidget.currentRowChanged.connect(self.change_section)

        self.tables_label = QLabel('Таблицы в базе данных')
        self.table_list = QListWidget()

        if self.db.is_connected():
            tables = self.db.get_tables()

            if tables is None:
                self.tables_label.setText("Ошибка загрузки таблиц")
            elif not tables:
                self.tables_label.setText("Таблиц нет")
            else:
                self.table_list.addItems(tables)

        else:
            self.tables_label.setText("Нет подключения к базе данных")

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

        self.listWidget.setCurrentRow(1)

    def load_table(self, table_name):
        self.model = QSqlRelationalTableModel(self, self.db.db)
        self.model.setEditStrategy(QSqlTableModel.EditStrategy.OnManualSubmit)
        self.model.setTable(table_name)

        relations = self.db.get_foreign_keys(table_name)

        if relations is None:
            print("Не удалось получить связи таблицы")
            return

        # Получаем описание столбцов текущей таблицы
        record = self.db.db.record(table_name)

        for column_name, foreign_table, foreign_column in relations:

            # Определяем номер столбца с внешним ключом
            column_index = record.indexOf(column_name)

            if column_index == -1:
                print("Не найден столбец:", column_name)
                continue

            # Настраиваем связь
            self.model.setRelation(
                column_index,
                QSqlRelation(
                    foreign_table,
                    foreign_column,
                    foreign_column
                )
            )

        if not self.model.select():
            print("Ошибка загрузки таблицы:")
            print(self.model.lastError().text())
            return

        self.table.setModel(self.model)
        self.table.setItemDelegate(QSqlRelationalDelegate(self.table))  

        self.table.selectionModel().selectionChanged.connect(
            lambda: self.delete_button.setEnabled(
                self.table.selectionModel().hasSelection()
            )
        ) 

    def save_changes(self):
        if not hasattr(self, "model"):
            return

        if self.model.submitAll():
            print("Изменения успешно сохранены!")
        else:
            print("Ошибка сохранения:")
            print(self.model.lastError().text())


    def cancel_changes(self):
        if not hasattr(self, "model"):
            return

        self.model.revertAll()
        print("Изменения отменены!")

    
    def open_add_dialog(self):
        if not hasattr(self, "model"):
            return

        table_name = self.model.tableName()

        dialog = AddRecordDialog(table_name, self)

        if dialog.exec():
            values = dialog.get_values()

            if self.db.insert_record(table_name, values):
                print("Запись успешно добавлена!")

                # Обновляем отображение таблицы
                self.model.select()

            else:
                print("Не удалось добавить запись")


    def delete_selected_record(self):
        if not hasattr(self, "model"):
            return

        selected = self.table.selectionModel().selectedRows()

        if not selected:
            return

        row = selected[0].row()

        table_name = self.model.tableName()

        primary_keys = self.db.get_primary_key(table_name)

        if not primary_keys:
            QMessageBox.warning(
                self,
                "Ошибка",
                "У таблицы не найден первичный ключ."
            )
            return

        record = self.model.record(row)

        values = []

        for key in primary_keys:
            column_index = record.indexOf(key)

            if column_index == -1:
                QMessageBox.warning(
                    self,
                    "Ошибка",
                    f"Не найден столбец первичного ключа: {key}"
                )
                return

            values.append(record.value(column_index))

        answer = QMessageBox.question(
            self,
            "Подтверждение удаления",
            "Вы действительно хотите удалить выбранную запись?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        if self.db.delete_record(table_name, primary_keys, values):
            self.model.select()
            self.delete_button.setEnabled(False)

            print("Запись успешно удалена!")

        else:
            QMessageBox.warning(
                self,
                "Ошибка",
                "Не удалось удалить запись. Проверьте консоль."
            )

    def change_section(self, index):
        self.pages.setCurrentIndex(index)

        # Список таблиц нужен только в разделе управления таблицами
        is_tables_section = (index == 1)

        self.tables_label.setVisible(is_tables_section)
        self.table_list.setVisible(is_tables_section)
        
    def execute_sql(self):
        # Получаем SQL-текст из редактора
        sql = self.sql_editor.toPlainText().strip()

        if not sql:
            QMessageBox.information(
                self,
                "SQL-запрос",
                "Введите SQL-запрос."
            )
            return

        # Создаём объект для выполнения запроса
        query = QSqlQuery(self.db.db)

        # Выполняем запрос
        if not query.exec(sql):
            QMessageBox.critical(
                self,
                "Ошибка SQL",
                query.lastError().text()
            )
            return

        # Проверяем, возвращает ли запрос таблицу с данными
        if query.isSelect():

            self.sql_result_model = QSqlQueryModel(self)

            self.sql_result_model.setQuery(query)

            if self.sql_result_model.lastError().isValid():
                QMessageBox.critical(
                    self,
                    "Ошибка получения результата",
                    self.sql_result_model.lastError().text()
                )
                return

            self.result_table.setModel(self.sql_result_model)

            self.result_label.setText(
                f"Результат запроса. "
                f"Строк получено: {self.sql_result_model.rowCount()}"
            )

        else:
            # Запрос не возвращает таблицу
            affected_rows = query.numRowsAffected()

            self.result_table.setModel(None)

            if affected_rows >= 0:
                message = (
                    f"Запрос успешно выполнен. "
                    f"Затронуто строк: {affected_rows}"
                )
            else:
                message = "SQL-команда успешно выполнена."

            self.result_label.setText(message)

            print(message)



def main():
    app = QApplication(sys.argv)

    db = DataBaseManager()

    # Пытаемся подключиться к базе
    connected = db.connect()

    if connected:
        print("Подключение к базе успешно!")
    else:
        print("Приложение запущено без подключения к базе.")

    # Создаём окно в любом случае
    window = MainWindow(db)
    window.show()

    exit_code = app.exec()

    db.close()

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
