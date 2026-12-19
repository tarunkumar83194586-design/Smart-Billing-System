
from Database import conn

class Customers:

    # def __init__(self, name , contact):
    #     # self.name = name
    #     # self.contact = contact
    #     pass
    @staticmethod
    def create_table():
        cur = conn.cursor()
        cur.execute(
            """CREATE TABLE IF NOT EXISTS customers(
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            contact VARCHAR(15) NOT NULL
            
            )"""
        )
        conn.commit()
        cur.close()

    @staticmethod
    def insert_customer(name ,contact):
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO customers(name ,contact)
            VALUES (%s,%s)""",
            (name , contact ),
        )
           
        conn.commit()
        cur.close()

    @staticmethod
    def update_customer(customer_id ,name = None ,contact = None):
        
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers where id = %s", (customer_id,))
        Customer = cur.fetchone()

        if not Customer:
            print(">>>>>>>Customer not Found!")
            cur.close()
            return
        update_fields = []
        if name:
            update_fields.append(f"name = '{name}' ")
        if contact:
            update_fields.append(f"contact = '{contact}' ")

        update_query = f"UPDATE customers SET {','.join(update_fields)} where id = %s "

        cur.execute(update_query,(customer_id,))

    
        conn.commit()
        cur.close()

    @staticmethod
    def delete_customer(customer_id):

        cur = conn.cursor()
        cur.execute(
            "DELETE FROM customers WHERE id =  %s",
            (customer_id,)
        ) 
        conn.commit()
        cur.close()

    @staticmethod
    def get_all_customers():
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers")
        customers = cur.fetchall()
        cur.close()
        return customers

    @staticmethod
    def customer_menu():
       
        while True:
            print("1.CREATE TABLE:")
            print("2.INSERT CUSTOMERS:")
            print("3.UPDATE CUSTOMERS:")
            print("4.DELETE CUSTOMERS:")
            print("5.VIEW CUSTOMERS:")
            print("0. Exit:")

            choice = int(input("Enter your choice:"))
            if choice ==1:
                Customers().create_table()
                print("<<<<<<<<Customer Table Created !>>>>>>>")

            elif choice == 2:
                name = input("Enter name:")
                contact = int(input("Entr customer contact no .."))
                Customers().insert_customer(name , contact)
                print("<<<<<<<<Customer Inserted !>>>>>>>")

            elif choice == 3:
                customer_id  = input("Enter customer_id:>>")
                name = input("Enter name:")
                contact = int(input("Entr customer contact no .."))
                Customers().update_customer(customer_id , name ,contact)
                print("<<<<<<<<Customer Table Update !>>>>>>>")


            elif choice == 4:
                customer_id  = input("Enter customer_id:>>")
                Customers().delete_customer(customer_id)
                print("<<<<<<<<Customer Table Deleted !>>>>>>>")

            elif choice == 5:
                customers = Customers().get_all_customers()
                print(customers)
                print("<<<<Customers Fetched! ")

            elif choice == 0:
                print("Exiting..")
                break
            else:
                print("Invalid Choice Please Try Again!....")

# Customers().customer_menu()