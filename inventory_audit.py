
import sqlite3
import csv

DB_NAME = "inventory.db"
LOW_STOCK_LIMIT = 5

def connect_db():
    return sqlite3.connect(DB_NAME)

def create_table():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL
            )
        """)

def add_product():
    name = input("Product name: ").strip()

    try:
        quantity = int(input("Quantity: "))
        price = float(input("Price: "))

        if not name or quantity < 0 or price < 0:
            print("Invalid product details!")
            return

        with connect_db() as conn:
            conn.execute("""
                INSERT INTO products (name, quantity, price)
                VALUES (?, ?, ?)
            """, (name, quantity, price))

        print("Product added successfully!")

    except ValueError:
        print("Enter valid numeric values!")

    except sqlite3.IntegrityError:
        print("Product already exists!")

def view_products():
    with connect_db() as conn:
        rows = conn.execute("""
            SELECT * FROM products ORDER BY id
        """).fetchall()

    print("\nID | Product | Quantity | Price")

    for row in rows:
        print(row)

    if not rows:
        print("No products found.")

def update_stock():
    try:
        product_id = int(input("Enter product ID: "))
        change = int(input("Enter stock change (+/-): "))

        with connect_db() as conn:
            cursor = conn.execute("""
                UPDATE products
                SET quantity = quantity + ?
                WHERE id = ? AND quantity + ? >= 0
            """, (change, product_id, change))

            if cursor.rowcount == 0:
                print("Product not found or insufficient stock!")
            else:
                print("Stock updated successfully!")

    except ValueError:
        print("Enter valid numbers!")

def low_stock_report():
    with connect_db() as conn:
        rows = conn.execute("""
            SELECT name, quantity
            FROM products
            WHERE quantity <= ?
            ORDER BY quantity
        """, (LOW_STOCK_LIMIT,)).fetchall()

    print("\nLOW STOCK ALERT")

    if rows:
        for name, quantity in rows:
            print(f"{name}: Only {quantity} units left")
    else:
        print("All products have sufficient stock.")

def export_report():
    with connect_db() as conn:
        rows = conn.execute("""
            SELECT id, name, quantity, price,
                   quantity * price AS stock_value
            FROM products
        """).fetchall()

    with open("inventory_report.csv", "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "ID", "Product", "Quantity",
            "Price", "Stock Value"
        ])

        writer.writerows(rows)

    print("Report exported to inventory_report.csv")

def main():
    create_table()

    while True:
        print("\n===== INVENTORY AUDIT SYSTEM =====")
        print("1. Add Product")
        print("2. View Products")
        print("3. Update Stock")
        print("4. Low Stock Report")
        print("5. Export CSV Report")
        print("6. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            add_product()
        elif choice == "2":
            view_products()
        elif choice == "3":
            update_stock()
        elif choice == "4":
            low_stock_report()
        elif choice == "5":
            export_report()
        elif choice == "6":
            print("Exiting system...")
            break
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()
