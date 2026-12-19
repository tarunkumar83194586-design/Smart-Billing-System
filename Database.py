import psycopg2

def connection():
    con = psycopg2.connect(
        host = "localhost",
        database  = "ecommerce",
        user = "postgres",
        password = "8319",
        port  = "5432",
    )


    if con:
        print(">>>>>>>Connection Established! ")
    else:
        print('>>>>>Connection Faild !')

    return con

conn = connection()