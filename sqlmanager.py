from PySide6.QtSql import QSqlDatabase, QSqlQuery


class DataBaseManager:
    def __init__(self):
        self.db = QSqlDatabase.addDatabase("QPSQL")
        self.db.setHostName("127.0.0.1")
        self.db.setPort(5432)
        self.db.setDatabaseName("postgres")
        self.db.setUserName("postgres")
        self.db.setPassword("admin")

    def connect(self):
        if not self.db.isValid():
            print("Драйвер QPSQL не загружен!")
            print(self.db.lastError().text())
            return False

        if self.db.open():
            print("Подключение успешно!")

            query = QSqlQuery(self.db)
            if query.exec("SELECT version()") and query.next():
                print("Версия PostgreSQL:", query.value(0))
            else:
                print("Не удалось получить версию:", query.lastError().text())

            return True

        print("Ошибка подключения:")
        print(self.db.lastError().text())
        return False

    def close(self):
        if self.db.isOpen():
            self.db.close()