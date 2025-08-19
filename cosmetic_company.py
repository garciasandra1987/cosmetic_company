import sqlite3
import sqlite3
from datetime import datetime

DB_NAME = "cosmetic_company.db"

# ------------------------
# DATABASE SETUP
# ------------------------
def create_tables():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Suppliers (
        SupplierID INTEGER PRIMARY KEY AUTOINCREMENT,
        SupplierName TEXT NOT NULL,
        ContactName TEXT,
        Phone TEXT,
        Email TEXT,
        Address TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Products (
        ProductID INTEGER PRIMARY KEY AUTOINCREMENT,
        ProductName TEXT NOT NULL,
        Category TEXT NOT NULL,
        Brand TEXT,
        Price REAL NOT NULL,
        Description TEXT,
        StockQuantity INTEGER NOT NULL,
        SupplierID INTEGER,
        CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Customers (
        CustomerID INTEGER PRIMARY KEY AUTOINCREMENT,
        FirstName TEXT NOT NULL,
        LastName TEXT NOT NULL,
        Email TEXT UNIQUE NOT NULL,
        Phone TEXT,
        Address TEXT,
        CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Orders (
        OrderID INTEGER PRIMARY KEY AUTOINCREMENT,
        CustomerID INTEGER NOT NULL,
        OrderDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        TotalAmount REAL NOT NULL,
        Status TEXT DEFAULT 'Pending',
        FOREIGN KEY (CustomerID) REFERENCES Customers(CustomerID)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS OrderDetails (
        OrderDetailID INTEGER PRIMARY KEY AUTOINCREMENT,
        OrderID INTEGER NOT NULL,
        ProductID INTEGER NOT NULL,
        Quantity INTEGER NOT NULL,
        Price REAL NOT NULL,
        FOREIGN KEY (OrderID) REFERENCES Orders(OrderID),
        FOREIGN KEY (ProductID) REFERENCES Products(ProductID)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Inventory (
        InventoryID INTEGER PRIMARY KEY AUTOINCREMENT,
        ProductID INTEGER NOT NULL,
        ChangeType TEXT CHECK(ChangeType IN ('IN', 'OUT')) NOT NULL,
        Quantity INTEGER NOT NULL,
        ChangeDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (ProductID) REFERENCES Products(ProductID)
    )
    """)

    conn.commit()
    conn.close()

# ------------------------
# FUNCTIONS
# ------------------------
def add_supplier():
    name = input("Supplier Name: ")
    contact = input("Contact Name: ")
    phone = input("Phone: ")
    email = input("Email: ")
    address = input("Address: ")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO Suppliers (SupplierName, ContactName, Phone, Email, Address)
    VALUES (?, ?, ?, ?, ?)
    """, (name, contact, phone, email, address))
    conn.commit()
    conn.close()
    print("✅ Supplier added.")

def add_product():
    name = input("Product Name: ")
    category = input("Category: ")
    brand = input("Brand: ")
    price = float(input("Price: "))
    description = input("Description: ")
    stock = int(input("Stock Quantity: "))
    supplier_id = int(input("Supplier ID: "))

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO Products (ProductName, Category, Brand, Price, Description, StockQuantity, SupplierID)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (name, category, brand, price, description, stock, supplier_id))
    cursor.execute("""
    INSERT INTO Inventory (ProductID, ChangeType, Quantity)
    VALUES ((SELECT ProductID FROM Products WHERE ProductName = ?), 'IN', ?)
    """, (name, stock))
    conn.commit()
    conn.close()
    print("✅ Product added.")

def add_customer():
    first = input("First Name: ")
    last = input("Last Name: ")
    email = input("Email: ")
    phone = input("Phone: ")
    address = input("Address: ")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO Customers (FirstName, LastName, Email, Phone, Address)
    VALUES (?, ?, ?, ?, ?)
    """, (first, last, email, phone, address))
    conn.commit()
    conn.close()
    print("✅ Customer added.")

def place_order():
    customer_id = int(input("Customer ID: "))
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    order_total = 0
    order_items = []

    while True:
        product_id = int(input("Product ID: "))
        quantity = int(input("Quantity: "))
        cursor.execute("SELECT Price, StockQuantity FROM Products WHERE ProductID = ?", (product_id,))
        product = cursor.fetchone()

        if not product:
            print("❌ Product not found.")
            continue

        price, stock = product
        if quantity > stock:
            print(f"❌ Not enough stock. Available: {stock}")
            continue

        order_items.append((product_id, quantity, price))
        order_total += price * quantity

        more = input("Add another product? (y/n): ").lower()
        if more != "y":
            break

    # Insert into Orders
    cursor.execute("""
    INSERT INTO Orders (CustomerID, TotalAmount, Status)
    VALUES (?, ?, 'Pending')
    """, (customer_id, order_total))
    order_id = cursor.lastrowid

    # Insert into OrderDetails & update stock
    for product_id, quantity, price in order_items:
        cursor.execute("""
        INSERT INTO OrderDetails (OrderID, ProductID, Quantity, Price)
        VALUES (?, ?, ?, ?)
        """, (order_id, product_id, quantity, price))
        cursor.execute("""
        UPDATE Products SET StockQuantity = StockQuantity - ? WHERE ProductID = ?
        """, (quantity, product_id))
        cursor.execute("""
        INSERT INTO Inventory (ProductID, ChangeType, Quantity)
        VALUES (?, 'OUT', ?)
        """, (product_id, quantity))

    conn.commit()
    conn.close()
    print("✅ Order placed successfully.")

def sales_report():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    for row in cursor.execute("""
    SELECT p.ProductName, SUM(od.Quantity) as TotalSold, SUM(od.Price * od.Quantity) as Revenue
    FROM OrderDetails od
    JOIN Products p ON od.ProductID = p.ProductID
    GROUP BY p.ProductName
    """):
        print(row)
    conn.close()

def low_stock():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()    git add <filename> # Stages a specific file
    for row in cursor.execute("""
    SELECT ProductName, StockQuantity FROM Products
    WHERE StockQuantity < 10
    """):
        print(row)
    conn.close()

# ------------------------
# MAIN MENU
# ------------------------
def main():
    create_tables()
    while True:
        print("\n📌 Cosmetic Company Menu")
        print("1. Add Supplier")
        print("2. Add Product")
        print("3. Add Customer")
        print("4. Place Order")
        print("5. Sales Report")
        print("6. Low Stock Alert")
        print("7. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            add_supplier()
        elif choice == "2":
            add_product()
        elif choice == "3":
            add_customer()
        elif choice == "4":
            place_order()
        elif choice == "5":
            sales_report()
        elif choice == "6":
            low_stock()
        elif choice == "7":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice.")

if __name__ == "__main__":
    main()
