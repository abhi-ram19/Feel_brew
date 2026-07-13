"""
database.py — SQLite data layer for Feel Brew.
"""

import sqlite3
import datetime
from contextlib import contextmanager

import auth

DB_PATH = "feel_brew.db"
DB_MODULE_VERSION = "database.py v3 — customer + admin auth"

DEFAULT_INVENTORY = [
    ("Coffee Beans", 5000, "g", 1000),
    ("Milk", 8000, "ml", 1500),
    ("Sugar", 3000, "g", 500),
    ("Chocolate", 2000, "g", 400),
    ("Vanilla Syrup", 1500, "ml", 300),
    ("Cream", 2000, "ml", 400),
]

CONSUMPTION = {
    "Coffee Beans": 18,
    "Milk": 120,
    "Sugar": 4,
    "Chocolate": 15,
    "Vanilla Syrup": 10,
    "Cream": 20,
}


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT UNIQUE,
                email TEXT,
                points INTEGER DEFAULT 0,
                password_hash TEXT,
                salt TEXT
            )
        """)
        # Backfill auth columns for DBs created before login/signup existed.
        c.execute("PRAGMA table_info(customers)")
        existing_cols = {row["name"] for row in c.fetchall()}
        if "password_hash" not in existing_cols:
            c.execute("ALTER TABLE customers ADD COLUMN password_hash TEXT")
        if "salt" not in existing_cols:
            c.execute("ALTER TABLE customers ADD COLUMN salt TEXT")

        c.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                name TEXT,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                date TEXT NOT NULL,
                subtotal REAL NOT NULL,
                discount REAL DEFAULT 0,
                gst REAL DEFAULT 0,
                total REAL NOT NULL,
                coupon_code TEXT,
                points_earned INTEGER DEFAULT 0,
                payment_status TEXT DEFAULT 'Paid',
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                coffee TEXT,
                size TEXT,
                milk TEXT,
                toppings TEXT,
                sugar INTEGER,
                quantity INTEGER DEFAULT 1,
                price REAL,
                FOREIGN KEY (order_id) REFERENCES orders (order_id)
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                rating INTEGER,
                review TEXT,
                date TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS inventory (
                item TEXT PRIMARY KEY,
                stock REAL NOT NULL,
                unit TEXT,
                threshold REAL
            )
        """)
        c.execute("SELECT COUNT(*) FROM inventory")
        if c.fetchone()[0] == 0:
            c.executemany(
                "INSERT INTO inventory (item, stock, unit, threshold) VALUES (?, ?, ?, ?)",
                DEFAULT_INVENTORY,
            )


def get_or_create_customer(name, phone, email=""):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM customers WHERE phone = ?", (phone,))
        row = c.fetchone()
        if row:
            return row["id"]
        c.execute(
            "INSERT INTO customers (name, phone, email, points) VALUES (?, ?, ?, 0)",
            (name, phone, email),
        )
        return c.lastrowid


def signup_customer(name, phone, password, email=""):
    """Creates a new customer account. Returns (success, message)."""
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id FROM customers WHERE phone = ?", (phone,))
        if c.fetchone():
            return False, "An account with this phone number already exists. Try logging in instead."
        hash_hex, salt_hex = auth.hash_password(password)
        c.execute(
            "INSERT INTO customers (name, phone, email, points, password_hash, salt) VALUES (?, ?, ?, 0, ?, ?)",
            (name, phone, email, hash_hex, salt_hex),
        )
        return True, "Account created! You can now log in."


def login_customer(phone, password):
    """Returns the customer row (dict-like sqlite3.Row) on success, else None."""
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM customers WHERE phone = ?", (phone,))
        row = c.fetchone()
        if not row or not row["password_hash"] or not row["salt"]:
            return None
        if auth.verify_password(password, row["password_hash"], row["salt"]):
            return dict(row)
        return None


def signup_admin(username, name, password, invite_code_ok):
    """invite_code_ok is a bool the caller already validated against the secret
    admin invite code — kept out of this module so the secret lives only in app.py."""
    if not invite_code_ok:
        return False, "Invalid admin invite code."
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id FROM admins WHERE username = ?", (username,))
        if c.fetchone():
            return False, "That admin username is already taken."
        hash_hex, salt_hex = auth.hash_password(password)
        c.execute(
            "INSERT INTO admins (username, name, password_hash, salt, created_at) VALUES (?, ?, ?, ?, ?)",
            (username, name, hash_hex, salt_hex, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        return True, "Admin account created! You can now log in."


def login_admin(username, password):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM admins WHERE username = ?", (username,))
        row = c.fetchone()
        if not row:
            return None
        if auth.verify_password(password, row["password_hash"], row["salt"]):
            return dict(row)
        return None


def get_customer_points(phone):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT points FROM customers WHERE phone = ?", (phone,))
        row = c.fetchone()
        return row["points"] if row else 0


def add_points(customer_id, points):
    with get_connection() as conn:
        conn.execute(
            "UPDATE customers SET points = points + ? WHERE id = ?",
            (points, customer_id),
        )


def create_order(customer_id, subtotal, discount, gst, total, coupon_code, points_earned):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute(
            """INSERT INTO orders
               (customer_id, date, subtotal, discount, gst, total, coupon_code, points_earned)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                customer_id,
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                subtotal, discount, gst, total, coupon_code, points_earned,
            ),
        )
        return c.lastrowid


def add_order_item(order_id, coffee, size, milk, toppings, sugar, quantity, price):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO order_items
               (order_id, coffee, size, milk, toppings, sugar, quantity, price)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (order_id, coffee, size, milk, toppings, sugar, quantity, price),
        )


def get_order_history(name=None, phone=None, date=None):
    query = """
        SELECT o.order_id, o.date, c.name, c.phone, oi.coffee, oi.size, oi.milk,
               oi.toppings, oi.sugar, oi.quantity, oi.price AS item_price,
               o.subtotal, o.discount, o.gst, o.total,
               o.coupon_code, o.points_earned
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        JOIN order_items oi ON oi.order_id = o.order_id
        WHERE 1=1
    """
    params = []
    if name:
        query += " AND c.name LIKE ?"
        params.append(f"%{name}%")
    if phone:
        query += " AND c.phone LIKE ?"
        params.append(f"%{phone}%")
    if date:
        query += " AND o.date LIKE ?"
        params.append(f"{date}%")
    query += " ORDER BY o.order_id DESC"

    import pandas as pd
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


def get_all_orders_full():
    import pandas as pd
    query = """
        SELECT o.order_id, o.date, c.name AS customer_name, c.phone,
               oi.coffee, oi.size, oi.milk, oi.toppings, oi.sugar, oi.quantity,
               o.subtotal, o.discount, o.gst, o.total, o.coupon_code
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        JOIN order_items oi ON oi.order_id = o.order_id
        ORDER BY o.date
    """
    with get_connection() as conn:
        return pd.read_sql_query(query, conn)


def get_top_customers(limit=5):
    import pandas as pd
    query = """
        SELECT c.name, c.phone, COUNT(o.order_id) AS orders, SUM(o.total) AS total_spent,
               c.points
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        GROUP BY c.id
        ORDER BY total_spent DESC
        LIMIT ?
    """
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=[limit])


def get_inventory_df():
    import pandas as pd
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM inventory", conn)
    df["status"] = df.apply(
        lambda r: "Low" if r["stock"] <= r["threshold"] else "Normal", axis=1
    )
    return df


def decrement_inventory(coffee, milk, toppings, sugar_cubes, is_coffee=True, quantity=1):
    if not is_coffee:
        return
    deductions = {"Coffee Beans": CONSUMPTION["Coffee Beans"] * quantity}
    if milk and milk != "None":
        deductions["Milk"] = CONSUMPTION["Milk"] * quantity
    if sugar_cubes:
        deductions["Sugar"] = CONSUMPTION["Sugar"] * sugar_cubes * quantity
    if coffee in ("Mocha", "Caramel Frappe") or toppings == "Chocolate Syrup":
        deductions["Chocolate"] = CONSUMPTION["Chocolate"] * quantity
    if coffee in ("Latte", "Iced Latte", "Vanilla Frappe"):
        deductions["Vanilla Syrup"] = CONSUMPTION["Vanilla Syrup"] * quantity
    if toppings == "Whipped Cream" or coffee in ("Caramel Frappe", "Vanilla Frappe"):
        deductions["Cream"] = CONSUMPTION["Cream"] * quantity

    with get_connection() as conn:
        c = conn.cursor()
        for item, amount in deductions.items():
            c.execute(
                "UPDATE inventory SET stock = MAX(stock - ?, 0) WHERE item = ?",
                (amount, item),
            )


def update_inventory_stock(item, new_stock):
    with get_connection() as conn:
        conn.execute("UPDATE inventory SET stock = ? WHERE item = ?", (new_stock, item))


def restock_item(item, add_amount):
    with get_connection() as conn:
        conn.execute(
            "UPDATE inventory SET stock = stock + ? WHERE item = ?", (add_amount, item)
        )


def add_feedback(name, rating, review):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO feedback (name, rating, review, date) VALUES (?, ?, ?, ?)",
            (name, rating, review, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )


def get_feedback_df():
    import pandas as pd
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM feedback ORDER BY id DESC", conn)


def get_today_stats():
    import pandas as pd
    today = datetime.date.today().strftime("%Y-%m-%d")
    with get_connection() as conn:
        orders_today = pd.read_sql_query(
            "SELECT * FROM orders WHERE date LIKE ?", conn, params=[f"{today}%"]
        )
        customers_today = pd.read_sql_query(
            """SELECT DISTINCT customer_id FROM orders WHERE date LIKE ?""",
            conn, params=[f"{today}%"],
        )
    revenue = orders_today["total"].sum() if not orders_today.empty else 0
    return {
        "orders": len(orders_today),
        "revenue": revenue,
        "customers": len(customers_today),
    }


def get_overall_stats():
    import pandas as pd
    with get_connection() as conn:
        orders = pd.read_sql_query("SELECT * FROM orders", conn)
    total_orders = len(orders)
    total_revenue = orders["total"].sum() if not orders.empty else 0
    avg_order_value = orders["total"].mean() if not orders.empty else 0
    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "avg_order_value": avg_order_value,
    }
