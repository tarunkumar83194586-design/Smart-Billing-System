import Database
from customers import Customers
from products import Product
from sales import Sales
from salesIteam import SaleItems




def main_menu():
    while True:
        print("1.Customer Management:")
        print("2.Product Management:")
        print("3.Sales Management:")
        print("4.Sales_Iteams Management:")
        print("5.Exit Application:")
        choice = int(input("Select Any Option:"))

        if choice == 1:
            Customers.customer_menu()
        elif choice == 2:
            Product.Product_menu()
        elif choice == 3:
            Sales.sales_menu()
        elif choice == 4:
            SaleItems.sales_Item_menu()
        elif choice == 0:
            print("Exiting Application!...")
            break
        else:
            print("Invalid Choice Please Try Again!!!..")

if  __name__ == "__main__":
    main_menu()