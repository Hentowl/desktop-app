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
            print(self.db.lastError().text())
            return False

        if self.db.open():
            return True

        print("Ошибка подключения:")
        print(self.db.lastError().text())
        return False

    def close(self):
        if self.db.isOpen():
            self.db.close()

    def get_tables(self):
        query = QSqlQuery(self.db)


        sql = """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
          AND table_type = 'BASE TABLE'
        ORDER BY table_name;
        """

        if not query.exec(sql):
            print('ошибка получения таблиц')
            return None

        tables = []

        while query.next():
            tables.append(query.value(0))

        return tables