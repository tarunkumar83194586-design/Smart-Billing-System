from Database import conn

class Sales:

    def __init__(self):
        pass

    @staticmethod
    def create_table():
        cur = conn.cursor()
        cur.execute(
            """CREATE TABLE IF NOT EXISTS   sales(
            id SERIAL PRIMARY KEY,
            customer_id  INTEGER NOT NULL,
            date DATE NOT NULL,
            total_amount DECIMAL(10,2) NOT NULL,

            CONSTRAINT fk_sales_items_customer
            FOREIGN KEY (customer_id)
            REFERENCES customers(id)
            ON DELETE CASCADE
            

            )"""
        )
        print("Sales Table create Successfully..")
        conn.commit()
        cur.close()


    @staticmethod
    def insert_Sales(customer_id , date , total_amount):
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO sales(customer_id , date , total_amount)
            VALUES (%s,%s,%s)""",
            (customer_id , date , total_amount,)
            
        )
        print("Sales Insert successfully...")
        conn.commit()
        cur.close()



    @staticmethod
    def update_Sales(sales_id , customer_id = None ,date = None , total_amount= None):
        cur = conn.cursor()
        cur.execute("SELECT * FROM sales WHERE id = %s",(sales_id,))
        sales = cur.fetchone()

        if not sales:
            print(">>>>>>Sales Not Found!....")
            cur.close()
            return
        update_field = []
        if customer_id:
            update_field.append(f"customer_id ='{customer_id}' ")

        if date:
            update_field.append(f"date = '{date}' ")

        if total_amount:
            update_field.append(f"total_amount= '{total_amount}'")
        


        update_query = f"UPDATE sales SET {','.join(update_field)} WHERE id = %s "

        cur.execute(update_query , (sales_id,))
        print("Sales Update Successfully.....")
        conn.commit()
        cur.close()


    @staticmethod
    def  delete_Sales(sales_id):
        cur = conn.cursor()
        cur.execute("DELETE FROM sales WHERE id = %s",(sales_id,))
        conn.commit()
        cur.close()


    @staticmethod
    def view_All_sales():
        cur = conn.cursor()
        cur.execute("SELECT * FROM sales")
        Sales = cur.fetchall()
        cur.close()
        return Sales

    @staticmethod
    def view_Sales_id(sales_id):
        cur = conn.cursor()
        cur.execute("SELECT * FROM sales WHERE id = %s",(sales_id,))
        Sales = cur.fetchall()
        cur.close()
        return Sales
    
    

    @staticmethod
    def generate_bill(sales_id):
        cur = conn.cursor()
        cur.execute("SELECT * FROM sale_items WHERE id = %s",(sales_id,))
        sale_items = cur.fetchall()
        total_amount = 0
        for item in sale_items:
            total_amount +=item[4] * item[3]

        cur.close()
        return total_amount
            
# Analytical Queries

    @staticmethod
    def total_Sales_by_date(start_date, end_date):
        cur = conn.cursor()
        cur.execute("SELECT SUM(total_amount) FROM sales WHERE date BETWEEN %s AND %s",(start_date,end_date,))
        total_sale = cur.fetchone()
        cur.close()
        return total_sale


    @staticmethod
    def get_top_selling_product():
        cur = conn.cursor()
        cur.execute(
            """SELECT product_id, SUM(quantity) as total_quantity 
            FROM sale_items
            GROUP BY product_id
            ORDER BY total_quantity DESC
            LIMIT 5""",
            
            )
        
        total_products = cur.fetchone()
        cur.close()
        return total_products

    @staticmethod
    def get_sale_by_customer(customer_id):
        cur = conn.cursor()
        cur.execute("SELECT  FROM sales WHERE customer_id =  %s",(customer_id,))
        Sales = cur.fetchall()
        cur.close()
        return Sales


    @staticmethod
    def sales_menu():
        
        while True:
            print("1.CREATE TABLE:")
            print("2.INSERT SalesS:")
            print("3.UPDATE SalesS:")
            print("4.DELETE SalesS:")
            print("5.VIEW ALL SalesS:")
            print("6 VIWE Sales BY Sales_ID:")
            print("7. generate_bill:")
            print("8.total_Sales_by_date:")
            print("9.get_top_selling_produc:")
            print("10.get_sale_by_customer:")
            

            print("0 Exit")
            choice = int(input("Enter your choice:"))
            if choice ==1:
                Sales().create_table()
                print("<<<<<<<<Sales Table Created !>>>>>>>")

            elif choice == 2:
                customer_id = input("Enter your Customer_id:")
                date = input("Enter your date:")
                total_amount = input("Enter your Total amount:")
                Sales().insert_Sales(customer_id , date , total_amount)
                print("<<<<<<<<Sales Inserted !>>>>>>>")


            elif choice == 3:
                sales_id = int(input("Enter Sales ID to update: "))
                customer_id = int(input("Enter your Customer_id:"))
                date = input("Enter your date:")
                total_amount = float(input("Enter your Total amount:"))
               
                Sales().update_Sales( sales_id , customer_id ,date , total_amount)
                print("<<<<<<<<Sales Table Update !>>>>>>>")


            elif choice == 4:
                sales_id  = input("Enter Sales_id:>>")
                Sales().delete_Sales(sales_id)
                print("<<<<<<<<Sales Table Deleted !>>>>>>>")

            elif choice == 5:
                sale = Sales().view_All_sales()
                print(sale)
                print("<<<< ALL Saless Fetched!... ")

            elif choice == 6:
                sales_id  = input("Enter Sales_id:>>")
                sale = Sales().view_Sales_id(sales_id)
                print(sale)
                print("<<<<Saless Fetched!... ")

            elif choice == 7:
                sales_id = input("Enter your sales Id:")
                sale = Sales().generate_bill(sales_id)
                print(sale)

            elif choice == 8:
                start_date = input("Enter start Date:")
                end_date = input("Enter end Date:")
                sale = Sales().total_Sales_by_date(start_date, end_date)
                print(sale)
                print("Total Sales By Day Found...")

            elif choice == 9:
                products = Sales().get_top_selling_product()
                print(products)
                print("TOP Selling Product Found...")

            elif choice == 10:
                customer_id = input("Enter customer_id:")
                products = Sales().get_sale_by_customer(customer_id)
                print(products)
                print("get_sale_by_customer...")


                


            elif choice == 0:
                print("Exiting...")
                break
            else:
                print("Invalid Choice Please Try Again!....")

# Sales().sales_menu()


