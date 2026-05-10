import sqlite3
import random
from datetime import datetime, timedelta

DB_NAME = "techgear.db"

def create_connection():
    return sqlite3.connect(DB_NAME)

def create_tables(conn):
    cursor = conn.cursor()
    
    # 1. Products Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL,
        stock_quantity INTEGER NOT NULL
    )
    """)
    
    # 2. Customers Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT UNIQUE,
        city TEXT NOT NULL,
        join_date TEXT
    )
    """)
    
    # 3. Sales Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        product_id INTEGER,
        date TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        total_price REAL NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers (id),
        FOREIGN KEY (product_id) REFERENCES products (id)
    )
    """)
    conn.commit()

def populate_data(conn):
    cursor = conn.cursor()
    
    # --- Check if data exists ---
    cursor.execute("SELECT count(*) FROM products")
    if cursor.fetchone()[0] > 0:
        print("⚠️  Database already populated. Skipping insertion.")
        return

    print("🌱 Seeding data...")

    # --- 1. Products (Expanded) ---
    products = [
        # Laptops
        ("MacBook Pro 16", "Laptop", 2400.00, 8),
        ("MacBook Pro 14", "Laptop", 1999.00, 12),
        ("Dell XPS 13", "Laptop", 1200.00, 15),
        ("Dell XPS 15", "Laptop", 1699.00, 10),
        ("Lenovo ThinkPad X1", "Laptop", 1500.00, 18),
        ("Lenovo ThinkPad T14", "Laptop", 1100.00, 22),
        ("HP Pavilion 15", "Laptop", 799.00, 25),
        ("ASUS VivoBook 15", "Laptop", 899.00, 20),
        
        # Smartphones
        ("iPhone 15", "Smartphone", 999.00, 30),
        ("iPhone 15 Pro", "Smartphone", 1199.00, 18),
        ("Samsung S24 Ultra", "Smartphone", 1299.00, 20),
        ("Samsung S24", "Smartphone", 899.00, 35),
        ("OnePlus 12", "Smartphone", 749.00, 28),
        ("Google Pixel 8", "Smartphone", 799.00, 22),
        
        # Tablets
        ("iPad Pro 12.9", "Tablet", 1099.00, 12),
        ("iPad Air", "Tablet", 599.00, 18),
        ("Samsung Galaxy Tab S9", "Tablet", 699.00, 15),
        
        # Accessories
        ("Sony WH-1000XM5", "Headphones", 348.00, 50),
        ("Bose QC45", "Headphones", 379.00, 35),
        ("Apple AirPods Pro", "Headphones", 249.00, 60),
        ("Logitech MX Master 3", "Accessories", 99.00, 100),
        ("Logitech MX Keys", "Accessories", 129.00, 80),
        ("Anker USB-C Cable", "Accessories", 19.99, 200),
        ("Apple USB-C Charger", "Accessories", 29.00, 150),
        ("Samsung 65W Charger", "Accessories", 49.99, 120),
    ]
    cursor.executemany("INSERT INTO products (name, category, price, stock_quantity) VALUES (?, ?, ?, ?)", products)

    # --- 2. Customers (Expanded) ---
    customers = [
        ("Rahul Sharma", "rahul@example.com", "Chennai", "2023-06-15"),
        ("Priya Patel", "priya@test.com", "Mumbai", "2023-07-10"),
        ("Amit Singh", "amit@demo.com", "Delhi", "2023-08-05"),
        ("Sneha Reddy", "sneha@tech.com", "Bangalore", "2023-06-20"),
        ("Vikram Malhotra", "vikram@corp.com", "Hyderabad", "2023-09-12"),
        ("Ananya Gupta", "ananya@mail.com", "Chennai", "2024-01-08"),
        ("Rohan Verma", "rohan@business.com", "Mumbai", "2024-02-14"),
        ("Divya Nair", "divya@online.com", "Bangalore", "2024-01-22"),
        ("Karan Yadav", "karan@startup.com", "Pune", "2024-03-05"),
        ("Neha Chopra", "neha@enterprise.com", "Delhi", "2024-02-28"),
    ]
    cursor.executemany("INSERT INTO customers (name, email, city, join_date) VALUES (?, ?, ?, ?)", customers)

    # --- 3. Sales (Much more comprehensive data) ---
    sales_data = []
    
    # Fetch IDs to map them correctly
    p_ids = [row[0] for row in cursor.execute("SELECT id FROM products").fetchall()]
    c_ids = [row[0] for row in cursor.execute("SELECT id FROM customers").fetchall()]
    
    # Generate sales data with realistic patterns
    # More recent dates have higher volume
    for days_ago in range(0, 180):  # 6 months of data
        # Create trend: more sales on recent dates
        if days_ago < 30:
            num_sales = random.randint(4, 8)  # Recent: high volume
        elif days_ago < 90:
            num_sales = random.randint(2, 5)  # Mid-period: medium volume
        else:
            num_sales = random.randint(1, 3)  # Old: low volume
        
        for _ in range(num_sales):
            cust_id = random.choice(c_ids)
            prod_id = random.choice(p_ids)
            qty = random.randint(1, 4)
            
            # Get price of chosen product
            price = cursor.execute("SELECT price FROM products WHERE id=?", (prod_id,)).fetchone()[0]
            total = price * qty
            
            sale_date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
            
            sales_data.append((cust_id, prod_id, sale_date, qty, total))

    cursor.executemany("INSERT INTO sales (customer_id, product_id, date, quantity, total_price) VALUES (?, ?, ?, ?, ?)", sales_data)
    
    conn.commit()
    print(f"✅ Database populated successfully!")
    print(f"   - {len(products)} products")
    print(f"   - {len(customers)} customers")
    print(f"   - {len(sales_data)} sales transactions")

if __name__ == "__main__":
    connection = create_connection()
    create_tables(connection)
    populate_data(connection)
    
    connection.close()