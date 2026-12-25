"""Deterministic synthetic dataset for the SQL Practice Lab.

All data in this project is synthetic/demo data generated in code with a
fixed random seed. It does not describe real customers, orders, or revenue.
"""

from __future__ import annotations

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

SEED = 42

SCHEMA = """
CREATE TABLE customers (
    customer_id   INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL,
    city          TEXT NOT NULL,
    segment       TEXT NOT NULL CHECK (segment IN ('Retail', 'SMB', 'Enterprise')),
    signup_date   TEXT NOT NULL
);

CREATE TABLE products (
    product_id   INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category     TEXT NOT NULL,
    unit_price   REAL NOT NULL CHECK (unit_price > 0)
);

CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY,
    employee_name TEXT NOT NULL,
    manager_id  INTEGER REFERENCES employees(employee_id),
    department  TEXT NOT NULL
);

CREATE TABLE orders (
    order_id     INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(customer_id),
    employee_id  INTEGER NOT NULL REFERENCES employees(employee_id),
    order_date   TEXT NOT NULL,
    status       TEXT NOT NULL CHECK (status IN ('completed', 'cancelled', 'returned'))
);

CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_id      INTEGER NOT NULL REFERENCES orders(order_id),
    product_id    INTEGER NOT NULL REFERENCES products(product_id),
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    discount_pct  REAL NOT NULL DEFAULT 0 CHECK (discount_pct >= 0 AND discount_pct < 100)
);
"""

FIRST_NAMES = [
    "Aarav", "Ananya", "Arjun", "Diya", "Kabir", "Meera", "Rohan", "Sara",
    "Vikram", "Priya", "Aditya", "Isha", "Karan", "Neha", "Rahul", "Sneha",
    "Varun", "Kavya", "Nikhil", "Pooja",
]
LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Singh", "Kumar", "Gupta", "Mehta", "Rao",
    "Nair", "Iyer",
]
CITIES = ["Delhi", "Mumbai", "Bengaluru", "Lucknow", "Pune", "Hyderabad", "Jaipur", "Chennai"]
SEGMENTS = ["Retail", "Retail", "Retail", "SMB", "SMB", "Enterprise"]

PRODUCTS = [
    ("Wireless Mouse", "Electronics", 899),
    ("Mechanical Keyboard", "Electronics", 3499),
    ("USB-C Hub", "Electronics", 2199),
    ("Noise-Cancel Headphones", "Electronics", 5999),
    ("Laptop Stand", "Accessories", 1299),
    ("Desk Lamp", "Accessories", 999),
    ("Notebook Pack", "Stationery", 349),
    ("Gel Pen Set", "Stationery", 249),
    ("Whiteboard", "Stationery", 1799),
    ("Office Chair", "Furniture", 8999),
    ("Standing Desk", "Furniture", 18999),
    ("Bookshelf", "Furniture", 6499),
    ("Water Bottle", "Lifestyle", 599),
    ("Backpack", "Lifestyle", 1999),
    ("Yoga Mat", "Lifestyle", 799),
    ("Coffee Mug", "Lifestyle", 399),
    ("Monitor 24 inch", "Electronics", 12499),
    ("Webcam HD", "Electronics", 2799),
    ("Printer Paper Ream", "Stationery", 299),
    ("Desk Organizer", "Accessories", 749),
    ("Phone Stand", "Accessories", 499),
    ("Bluetooth Speaker", "Electronics", 2499),
    ("Table Clock", "Accessories", 649),
    ("Floor Lamp", "Furniture", 3299),
]

EMPLOYEES = [
    (1, "Demo Manager One", None, "Sales"),
    (2, "Demo Manager Two", None, "Sales"),
    (3, "Demo Rep A", 1, "Sales"),
    (4, "Demo Rep B", 1, "Sales"),
    (5, "Demo Rep C", 2, "Sales"),
    (6, "Demo Rep D", 2, "Sales"),
    (7, "Demo Analyst A", 1, "Analytics"),
    (8, "Demo Analyst B", 2, "Analytics"),
]


def build_database(db_path: str | Path = ":memory:") -> sqlite3.Connection:
    """Create the synthetic database and return an open connection.

    The same seed always produces the same dataset, so query results in the
    README/tests are reproducible.
    """
    rng = random.Random(SEED)
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)

    customers = []
    used_names: set[str] = set()
    for customer_id in range(1, 61):
        while True:
            name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
            if name not in used_names:
                used_names.add(name)
                break
        signup = date(2024, 1, 1) + timedelta(days=rng.randrange(0, 540))
        customers.append(
            (customer_id, name, rng.choice(CITIES), rng.choice(SEGMENTS), signup.isoformat())
        )
    conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", customers)

    conn.executemany(
        "INSERT INTO products VALUES (?, ?, ?, ?)",
        [(i, name, category, price) for i, (name, category, price) in enumerate(PRODUCTS, 1)],
    )
    conn.executemany("INSERT INTO employees VALUES (?, ?, ?, ?)", EMPLOYEES)

    orders = []
    order_items = []
    item_id = 1
    # Customers 56-60 deliberately get no orders, so LEFT JOIN / NOT EXISTS
    # practice queries have something interesting to find.
    active_customers = list(range(1, 56))
    sales_reps = [3, 4, 5, 6]
    for order_id in range(1, 301):
        order_date = date(2025, 1, 1) + timedelta(days=rng.randrange(0, 365))
        status = rng.choices(
            ["completed", "cancelled", "returned"], weights=[88, 7, 5]
        )[0]
        orders.append(
            (
                order_id,
                rng.choice(active_customers),
                rng.choice(sales_reps),
                order_date.isoformat(),
                status,
            )
        )
        for product_id in rng.sample(range(1, len(PRODUCTS) + 1), rng.randint(1, 4)):
            order_items.append(
                (
                    item_id,
                    order_id,
                    product_id,
                    rng.randint(1, 5),
                    rng.choice([0, 0, 0, 5, 10, 15, 20]),
                )
            )
            item_id += 1

    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", orders)
    conn.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", order_items)
    conn.commit()
    return conn


if __name__ == "__main__":
    connection = build_database("practice.db")
    for table in ("customers", "products", "employees", "orders", "order_items"):
        count = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count} rows (synthetic)")
    connection.close()
