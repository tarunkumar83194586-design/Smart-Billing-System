from Database import conn

class Product:

    def __init__(self):
        pass

    @staticmethod

    def create_table():
        cur = conn.cursor()
        cur.execute(
            """CREATE TABLE IF NOT EXISTS products(
            id SERIAL PRIMARY KEY,
            name VARCHAR(100),
            description TEXT NOT NULL,
            price DECIMAL(10,2) NOT NULL,
            quantity INTEGER NOT NULL

            )"""
        )
        print("Product Table create Successfully..")
        conn.commit()
        cur.close()


    @staticmethod
    def insert_product(name ,description , price ,quantity):
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO products(name,description,price ,quantity)
            VALUES (%s,%s,%s,%s)""",
            (name,description,price ,quantity)
            
        )
        print("Product Insert successfully...")
        conn.commit()
        cur.close()

    @staticmethod
    def update_product(product_id ,name =None ,description= None , price= None ,quantity = None):
        cur = conn.cursor()
        cur.execute("SELECT * FROM products WHERE id = %s",(product_id,))
        product = cur.fetchone()

        if not product:
            print(">>>>>>Product Not Found!....")
            cur.close()
            return
        update_field = []
        if name:
            update_field.append(f"name ='{name}' ")

        if description:
            update_field.append(f"description = '{description}' ")

        if price:
            update_field.append(f"price= '{price}'")
        
        if quantity:
            update_field.append(f"quantity= '{quantity}'")

        update_query = f"UPDATE products SET {','.join(update_field)} WHERE id = %s "

        cur.execute(update_query , (product_id,))
        print("Product Update Successfully.....")
        conn.commit()
        cur.close()

    @staticmethod
    def  delete_product(product_id):
        cur = conn.cursor()
        cur.execute("DELETE FROM products WHERE id = %s",(product_id,))
        conn.commit()
        cur.close()

    @staticmethod
    def view_All_products():
        cur = conn.cursor()
        cur.execute("SELECT * FROM products")
        products = cur.fetchall()
        cur.close()
        return products
        

    @staticmethod
    def view_product_id(product_id):
        cur = conn.cursor()
        cur.execute("SELECT * FROM products WHERE id = %s",(product_id,))
        products = cur.fetchall()
        cur.close()
        return products
            


    @staticmethod
    def Product_menu():
        
        while True:
            print("1.CREATE TABLE:")
            print("2.INSERT PRODUCTS:")
            print("3.UPDATE PRODUCTS:")
            print("4.DELETE PRODUCTS:")
            print("5.VIEW ALL PRODUCTS:")
            print("6 VIWE PRODUCT BY PRODUCT_ID:")
            print("0 Exit")
            choice = int(input("Enter your choice:"))
            if choice ==1:
                Product().create_table()
                print("<<<<<<<<product Table Created !>>>>>>>")

            elif choice == 2:
                name = input("Enter product name:")
                description = input("Entr product description:")
                price = int(input("Enter product Price:"))
                quantity = int(input("Enter product Quantity"))
                Product().insert_product(name ,description,price,quantity)
                print("<<<<<<<<Product Inserted !>>>>>>>")

            elif choice == 3:
                Product_id  = input("Enter Product_id:>>")
                name = input("Enter product name:")
                description = input("Entr product description:")
                price = int(input("Enter product Price:"))
                quantity = int(input("Enter product Quantity"))
                Product().update_product(Product_id ,name ,description,price,quantity)
                print("<<<<<<<<Product Table Update !>>>>>>>")


            elif choice == 4:
                Product_id  = input("Enter Product_id:>>")
                Product().delete_product(Product_id)
                print("<<<<<<<<Product Table Deleted !>>>>>>>")

            elif choice == 5:
                Products = Product().view_All_products()
                print(Products)
                print("<<<< ALL Products Fetched!... ")

            elif choice == 6:
                product_id  = input("Enter Product_id:>>")
                product = Product().view_product_id(product_id)
                print(product)
                print("<<<<Products Fetched!... ")

            elif choice == 0:
                print("Exiting...")
                break
            else:
                print("Invalid Choice Please Try Again!....")

# Product().Product_menu()


