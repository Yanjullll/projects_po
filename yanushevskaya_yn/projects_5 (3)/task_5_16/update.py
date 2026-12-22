# 1. Подключение к базе данных и выполнение SQL-запроса
import psycopg2
import pandas as pd

try:
    # 2. Устанавливаем соединение с shop_db
    connection = psycopg2.connect(
        host="127.0.0.1",
        port="5432",
        user="postgres",
        password="example",
        database="shop_db"
    )

    # 3. Выполняем SQL-запросы и выводим таблицы со столбцами
    for table in ("product", "price", "suppliers"):
        print(f"\nТаблица {table}:")
        df = pd.read_sql(f"SELECT * FROM {table};", connection)
        print(df.to_string(index=False))

    # 4. Закрываем соединение
    connection.close()
except Exception as error:
    print(f"Ошибка: {error}")
