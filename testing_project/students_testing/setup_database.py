import psycopg2
import os
import sys

def setup_database():
    # Устанавливаем переменные окружения для кодировки
    os.environ['PGCLIENTENCODING'] = 'UTF8'
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    
    print("=== Настройка базы данных ===")
    
    try:
        # Подключаемся к postgres для создания БД
        print("\nПодключение к PostgreSQL...")
        conn = psycopg2.connect(
            dbname="postgres",
            user="postgres",
            password="postgres",  # Измените на правильный пароль
            host="127.0.0.1",
            port="5432",
            options="-c client_encoding=UTF8"
        )
        conn.autocommit = True
        
        with conn.cursor() as cur:
            # Проверяем существование пользователя
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = 'students_testing_user'")
            if not cur.fetchone():
                print("Создание пользователя students_testing_user...")
                cur.execute("CREATE USER students_testing_user WITH PASSWORD 'students_testing_user'")
                print("Пользователь создан")
            else:
                print("Пользователь students_testing_user уже существует")
            
            # Проверяем существование базы данных
            cur.execute("SELECT 1 FROM pg_database WHERE datname = 'students_testing'")
            if not cur.fetchone():
                print("Создание базы данных students_testing...")
                cur.execute("""
                    CREATE DATABASE students_testing
                    WITH OWNER = students_testing_user
                    ENCODING = 'UTF8'
                    LC_COLLATE = 'Russian_Russia.utf8'
                    LC_CTYPE = 'Russian_Russia.utf8'
                    TEMPLATE template0
                """)
                print("База данных создана")
            else:
                print("База данных students_testing уже существует")
                
                # Если база существует, пробуем изменить её кодировку
                print("Обновление кодировки существующей базы данных...")
                cur.execute("""
                    UPDATE pg_database SET 
                    encoding = pg_char_to_encoding('UTF8'),
                    datcollate = 'Russian_Russia.utf8',
                    datctype = 'Russian_Russia.utf8'
                    WHERE datname = 'students_testing'
                """)
            
            # Устанавливаем права
            print("Настройка прав доступа...")
            cur.execute("GRANT ALL PRIVILEGES ON DATABASE students_testing TO students_testing_user")
            
        conn.close()
        print("\nПервичная настройка базы данных завершена")
        
        # Проверяем подключение к новой базе
        print("\nПроверка подключения к новой базе данных...")
        test_conn = psycopg2.connect(
            dbname="students_testing",
            user="students_testing_user",
            password="students_testing_user",
            host="127.0.0.1",
            port="5432",
            options="-c client_encoding=UTF8"
        )
        with test_conn.cursor() as cur:
            cur.execute("SHOW client_encoding")
            print(f"Кодировка клиента: {cur.fetchone()[0]}")
            cur.execute("SHOW server_encoding")
            print(f"Кодировка сервера: {cur.fetchone()[0]}")
            cur.execute("SHOW lc_collate")
            print(f"LC_COLLATE: {cur.fetchone()[0]}")
            cur.execute("SHOW lc_ctype")
            print(f"LC_CTYPE: {cur.fetchone()[0]}")
        
        test_conn.close()
        print("Проверка подключения успешна")
        
    except Exception as e:
        print(f"\nОшибка: {str(e)}")
        print("Тип ошибки:", type(e))
        import traceback
        print("\nПолный стек ошибки:")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    setup_database() 