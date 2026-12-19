import os
import psycopg2


def connection():
    try:
        database_url = os.environ["DATABASE_URL"]

        con = psycopg2.connect(
            database_url,
            sslmode="require"
        )

        print(">>>>>>> Connection Established!")
        return con

    except Exception as e:
        print(">>>>>>> Connection Failed!")
        print(e)
        raise


conn = connection()
