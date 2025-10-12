import sys
import locale
import os
import subprocess
import platform

def check_postgres_service():
    try:
        result = subprocess.run(['sc', 'query', 'postgresql'], capture_output=True, text=True)
        return "RUNNING" in result.stdout
    except Exception as e:
        return f"Ошибка при проверке службы: {str(e)}"

def print_system_info():
    print("\nСистемная информация:")
    print(f"Операционная система: {platform.system()} {platform.release()}")
    print(f"Версия Python: {sys.version}")
    print(f"Кодировка Python по умолчанию: {sys.getdefaultencoding()}")
    print(f"Кодировка файловой системы: {sys.getfilesystemencoding()}")
    print(f"Системная локаль: {locale.getpreferredencoding()}")
    print(f"Текущая локаль: {locale.getlocale()}")
    print(f"LANG: {os.environ.get('LANG', 'не установлено')}")
    print(f"LC_ALL: {os.environ.get('LC_ALL', 'не установлено')}")
    print(f"PYTHONIOENCODING: {os.environ.get('PYTHONIOENCODING', 'не установлено')}")
    print(f"PGCLIENTENCODING: {os.environ.get('PGCLIENTENCODING', 'не установлено')}")

def main():
    print("=== Диагностика системы ===")
    print_system_info()
    
    print("\nПроверка службы PostgreSQL:")
    postgres_status = check_postgres_service()
    print(f"Статус службы PostgreSQL: {postgres_status}")
    
    print("\nПроверка подключения к PostgreSQL:")
    try:
        # Пробуем получить версию PostgreSQL
        result = subprocess.run(['psql', '--version'], capture_output=True, text=True)
        print(f"Версия PostgreSQL: {result.stdout.strip()}")
    except Exception as e:
        print(f"Ошибка при проверке версии PostgreSQL: {str(e)}")

if __name__ == "__main__":
    main() 