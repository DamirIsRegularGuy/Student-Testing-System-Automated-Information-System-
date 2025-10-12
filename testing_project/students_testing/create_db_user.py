import psycopg2
import os

# Set environment variables for encoding
os.environ['PGCLIENTENCODING'] = 'WIN1251'

def create_user_and_db():
    try:
        # First try to connect as postgres superuser
        conn = psycopg2.connect(
            dbname="postgres",
            user="postgres",
            password="postgres",
            host="127.0.0.1",
            port="5432"
        )
        conn.autocommit = True
        
        with conn.cursor() as cur:
            # Check if user exists
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname='students_testing_user'")
            if not cur.fetchone():
                print("Creating user 'students_testing_user'...")
                cur.execute("CREATE USER students_testing_user WITH PASSWORD 'students_testing_user'")
                print("User created successfully")
            else:
                print("User 'students_testing_user' already exists")
            
            # Check if database exists
            cur.execute("SELECT 1 FROM pg_database WHERE datname='students_testing'")
            if not cur.fetchone():
                print("Creating database 'students_testing'...")
                cur.execute("CREATE DATABASE students_testing WITH OWNER = students_testing_user")
                print("Database created successfully")
            else:
                print("Database 'students_testing' already exists")
                
            # Grant privileges
            cur.execute("GRANT ALL PRIVILEGES ON DATABASE students_testing TO students_testing_user")
            print("Granted privileges to user")
        
        conn.close()
        print("\nDatabase setup completed successfully")
        
    except Exception as e:
        print(f"\nError occurred: {str(e)}")
        print(f"Error type: {type(e)}")
        import traceback
        print("\nFull traceback:")
        traceback.print_exc()

if __name__ == "__main__":
    create_user_and_db() 