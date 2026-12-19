from Database import conn

class SaleItems:

    @staticmethod
    def create_table():

        cur = conn.cursor()
        cur.execute(
            """CREATE TABLE IF NOT EXISTS sale_items(
            id SERIAL PRIMARY KEY,
            sale_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price DECIMAL (10,2) NOT NULL,

            CONSTRAINT fk_sales_items_products
            FOREIGN KEY (product_id)
            REFERENCES products(id)
            ON DELETE CASCADE,

            CONSTRAINT fk_sales_items_sale
            FOREIGN KEY (sale_id)
            REFERENCES sales(id)
            ON DELETE CASCADE

            )"""
        )
        conn.commit()
        cur.close()

    @staticmethod
    def sales_Item_menu():

        while True:
            print("1.Create Table..")
            print("0. Exist ")

            choice = int(input("Enter any choice:"))
            if choice == 1:
                SaleItems().create_table()
                print("<<<<<<<<Customer Table Created !>>>>>>>")
            elif choice == 0:
                print("Exiting!...")
                break
            else:
                print("Invalid Choice Please Try Again!!!..")
    