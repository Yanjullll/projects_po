# 1. Подключение к базе данных и выполнение SQL-запроса
import psycopg2

try:
    # 2. Устанавливаем соединение с testdb
    connection = psycopg2.connect(
        host="127.0.0.1",
        port="5432",
        user="postgres",
        password="example",
        database="testdb"
    )
    cursor = connection.cursor()

    # 3. Выполняем SQL-запрос: считаем количество студентов
    cursor.execute("SELECT count(*) FROM students;")
    result = cursor.fetchone()
    print(f"Количество студентов в базе: {result[0]}")

    # 4. Закрываем курсор и соединение
    cursor.close()
    connection.close()
except Exception as error:
    print(f"Ошибка: {error}")
