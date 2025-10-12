import psycopg2
import sys
import locale
import os

def print_system_info():
    print("\nИнформация о системе:")
    print(f"Версия Python: {sys.version}")
    print(f"Кодировка по умолчанию: {sys.getdefaultencoding()}")
    print(f"Кодировка файловой системы: {sys.getfilesystemencoding()}")
    print(f"Локаль системы: {locale.getpreferredencoding()}")
    print(f"Текущая локаль: {locale.getlocale()}")

print("Запуск теста подключения к базе данных...")
print_system_info()

try:
    print("\nПопытка подключения к базе данных...")
    conn = psycopg2.connect(
        dbname="students_testing",
        user="students_testing_user",
        password="students_testing_user",
        host="127.0.0.1",
        port="5432",
        options=f"-c client_encoding=WIN1251 -c default_transaction_encoding=WIN1251 -c server_encoding=WIN1251"
    )
    print("Подключение успешно!")
    
    with conn.cursor() as cur:
        # Проверяем кодировки
        print("\nПроверка настроек кодировки:")
        cur.execute("SHOW client_encoding")
        print(f"Кодировка клиента: {cur.fetchone()[0]}")
        
        cur.execute("SHOW server_encoding")
        print(f"Кодировка сервера: {cur.fetchone()[0]}")
        
        # Проверяем таблицы
        print("\nСписок таблиц в базе данных:")
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = cur.fetchall()
        for table in tables:
            print(f"- {table[0]}")
        
        # Пробуем прочитать данные
        if tables:
            test_table = tables[0][0]
            print(f"\nТестовое чтение данных из таблицы {test_table}:")
            cur.execute(f"SELECT * FROM {test_table} LIMIT 1")
            row = cur.fetchone()
            if row:
                print(f"Успешно прочитана строка: {row}")
            else:
                print("Таблица пуста")
    
    conn.close()
    print("\nПодключение закрыто")

except Exception as e:
    print(f"\nПроизошла ошибка: {str(e)}")
    print(f"Тип ошибки: {type(e)}")
    import traceback
    print("\nПолный стек ошибки:")
    traceback.print_exc()

finally:
    print("\nТест завершен")