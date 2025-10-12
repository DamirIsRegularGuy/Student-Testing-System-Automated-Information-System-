-- Создаем базу данных
CREATE DATABASE students_testing;

-- Создаем пользователя с паролем
CREATE USER students_testing_user WITH PASSWORD 'students_testing_user';

-- Даем пользователю все права на базу данных
GRANT ALL PRIVILEGES ON DATABASE students_testing TO students_testing_user;

-- При необходимости можно дать пользователю права на все схемы и таблицы
\c students_testing -- Подключаемся к созданной базе данных

-- Даем права на все таблицы и схемы в текущей базе данных
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO students_testing_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO students_testing_user;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO students_testing_user;

GRANT ALL PRIVILEGES ON DATABASE students_testing TO students_testing_user;
ALTER ROLE students_testing_user SET search_path TO public;


GRANT USAGE, CREATE ON SCHEMA public TO students_testing_user;