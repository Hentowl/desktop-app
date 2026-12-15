
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit
)


class AddRecordDialog(QDialog):
    def __init__(self, table_name, parent=None):
        super().__init__(parent)

        self.table_name = table_name

        self.setWindowTitle("Добавление записи")
        self.setMinimumWidth(400)

        # Основной layout окна
        self.main_layout = QVBoxLayout()

        # Заголовок
        self.title_label = QLabel(
            f"Добавление записи в таблицу: {table_name}"
        )

        self.main_layout.addWidget(self.title_label)

        # Получаем структуру выбранной таблицы
        self.fields = self.parent().db.get_table_fields(
            self.table_name
        )

        # Словарь для хранения полей ввода
        self.inputs = {}

        if self.fields is None:
            self.main_layout.addWidget(
                QLabel("Не удалось получить структуру таблицы")
            )

        else:
            for field in self.fields:

                # Пропускаем автоматически генерируемые поля
                if field["auto_value"]:
                    continue

                field_name = field["name"]

                # Создаём подпись
                label = QLabel(field_name)

                # Создаём поле ввода
                input_field = QLineEdit()

                input_field.setPlaceholderText(
                    f"Введите значение: {field_name}"
                )

                # Добавляем элементы в окно
                self.main_layout.addWidget(label)
                self.main_layout.addWidget(input_field)

                # Сохраняем поле ввода в словаре
                self.inputs[field_name] = input_field

        # Панель кнопок
        self.buttons_layout = QHBoxLayout()

        self.add_button = QPushButton("Добавить")
        self.cancel_button = QPushButton("Отмена")

        self.buttons_layout.addWidget(self.add_button)
        self.buttons_layout.addWidget(self.cancel_button)

        self.main_layout.addLayout(self.buttons_layout)

        self.setLayout(self.main_layout)

        # Обработка кнопок
        self.add_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

    def get_values(self):
        values = {}

        for field_name, input_field in self.inputs.items():
            values[field_name] = input_field.text()

        return values
