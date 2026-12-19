import os
import psycopg2

def connection():
    try:
        con = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            database=os.getenv("DB_NAME", "ecommerce"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "8319"),
            port=os.getenv("DB_PORT", "5432"),
            sslmode=os.getenv("DB_SSLMODE", "prefer")
        )

        print(">>>>>>> Connection Established!")
        return con

    except Exception as e:
        print(">>>>>>> Connection Failed!")
        print(e)
        raise

conn = connection()
