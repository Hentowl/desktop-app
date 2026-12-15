from PySide6.QtSql import QSqlDatabase, QSqlQuery


class DataBaseManager:
    def __init__(self):
        self.db = QSqlDatabase.addDatabase("QPSQL")
        self.db.setHostName("127.0.0.1")
        self.db.setPort(5432)
        self.db.setDatabaseName("kursach")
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
        if not self.db.isOpen():
            print("База данных не подключена.")
            return None

        query = QSqlQuery(self.db)

        sql = """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        AND table_type = 'BASE TABLE'
        ORDER BY table_name;
        """

        if not query.exec(sql):
            print("Ошибка получения таблиц:")
            print(query.lastError().text())
            return None

        tables = []

        while query.next():
            tables.append(query.value(0))

        return tables

    def get_foreign_keys(self, table_name):
        query = QSqlQuery(self.db)

        sql = """
            SELECT
                kcu.column_name,
                ccu.table_name,
                ccu.column_name
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.constraint_schema = kcu.constraint_schema
            JOIN information_schema.constraint_column_usage AS ccu
                ON ccu.constraint_name = tc.constraint_name
                AND ccu.constraint_schema = tc.constraint_schema
            WHERE tc.constraint_type = 'FOREIGN KEY'
            AND tc.table_schema = 'public'
            AND tc.table_name = :table_name
            ORDER BY kcu.column_name;
        """

        query.prepare(sql)
        query.bindValue(":table_name", table_name)

        if not query.exec():
            print("Ошибка получения внешних ключей:")
            print(query.lastError().text())
            return None

        relations = []

        while query.next():
            relations.append((
                query.value(0),  # Столбец текущей таблицы
                query.value(1),  # Связанная таблица
                query.value(2)   # Столбец связанной таблицы
            ))

        return relations

    
    def get_table_fields(self, table_name):
        query = QSqlQuery(self.db)

        sql = """
            SELECT
                column_name,
                is_identity,
                column_default,
                data_type
            FROM information_schema.columns
            WHERE table_schema = 'public'
            AND table_name = :table_name
            ORDER BY ordinal_position
        """

        if not query.prepare(sql):
            print(query.lastError().text())
            return None

        query.bindValue(":table_name", table_name)

        if not query.exec():
            print(query.lastError().text())
            return None

        fields = []

        while query.next():
            column_name = query.value(0)
            is_identity = query.value(1)
            column_default = query.value(2)
            data_type = query.value(3)

            auto_value = (
                is_identity == "YES"
                or (
                    column_default is not None
                    and "nextval(" in column_default
                )
            )

            fields.append({
                "name": column_name,
                "auto_value": auto_value,
                "type": data_type
            })

        return fields

    
    def insert_record(self, table_name, values):
        query = QSqlQuery(self.db)

        # Экранируем названия таблицы и столбцов.
        # Это важно, в том числе для русских имён и пробелов.
        def quote_identifier(name):
            return '"' + name.replace('"', '""') + '"'

        quoted_table = quote_identifier(table_name)

        if values:
            columns = list(values.keys())

            quoted_columns = [
                quote_identifier(column)
                for column in columns
            ]

            placeholders = [
                f":value{i}"
                for i in range(len(columns))
            ]

            sql = (
                f'INSERT INTO "public".{quoted_table} '
                f'({", ".join(quoted_columns)}) '
                f'VALUES ({", ".join(placeholders)})'
            )

        else:
            sql = f'INSERT INTO "public".{quoted_table} DEFAULT VALUES'

        if not query.prepare(sql):
            print("Ошибка подготовки запроса:")
            print(query.lastError().text())
            return False

        for i, value in enumerate(values.values()):
            query.bindValue(f":value{i}", value)

        if not query.exec():
            print("Ошибка добавления записи:")
            print(query.lastError().text())
            return False

        return True


    def get_primary_key(self, table_name):
        query = QSqlQuery(self.db)

        sql = """
            SELECT kcu.column_name
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema = kcu.table_schema
            WHERE tc.constraint_type = 'PRIMARY KEY'
            AND tc.table_schema = 'public'
            AND tc.table_name = :table_name
            ORDER BY kcu.ordinal_position
        """

        if not query.prepare(sql):
            print(query.lastError().text())
            return None

        query.bindValue(":table_name", table_name)

        if not query.exec():
            print(query.lastError().text())
            return None

        primary_keys = []

        while query.next():
            primary_keys.append(query.value(0))

        return primary_keys

    def delete_record(self, table_name, primary_keys, values):
        query = QSqlQuery(self.db)

        def quote_identifier(name):
            return '"' + name.replace('"', '""') + '"'

        conditions = []

        for i, column in enumerate(primary_keys):
            conditions.append(
                f'{quote_identifier(column)} = :value{i}'
            )

        sql = (
            f'DELETE FROM "public".{quote_identifier(table_name)} '
            f'WHERE {" AND ".join(conditions)}'
        )

        if not query.prepare(sql):
            print("Ошибка подготовки удаления:")
            print(query.lastError().text())
            return False

        for i, value in enumerate(values):
            query.bindValue(f":value{i}", value)

        if not query.exec():
            print("Ошибка удаления:")
            print(query.lastError().text())
            return False

        if query.numRowsAffected() != 1:
            print("Не удалось однозначно определить удалённую запись.")
            return False

        return True

    def is_connected(self):
        return self.db.isOpen()

