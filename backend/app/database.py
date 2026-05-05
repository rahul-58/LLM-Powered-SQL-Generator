from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from app.config import settings


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

engine: Engine = create_engine(settings.database_url, future=True)


@contextmanager
def get_connection():
    with engine.begin() as connection:
        yield connection


def initialize_demo_db() -> None:
    schema_sql = """
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        city TEXT NOT NULL,
        email TEXT NOT NULL,
        signup_date TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL
    );

    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        order_date TEXT NOT NULL,
        status TEXT NOT NULL,
        total_amount REAL NOT NULL,
        FOREIGN KEY(customer_id) REFERENCES customers(id)
    );

    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY,
        order_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price REAL NOT NULL,
        FOREIGN KEY(order_id) REFERENCES orders(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    );
    """

    seed_sql = """
    INSERT OR IGNORE INTO customers (id, name, city, email, signup_date) VALUES
        (1, 'Alice Johnson', 'San Jose', 'alice@example.com', '2025-01-10'),
        (2, 'Bob Smith', 'San Francisco', 'bob@example.com', '2025-02-05'),
        (3, 'Carla Gomez', 'Austin', 'carla@example.com', '2025-02-20'),
        (4, 'David Lee', 'Seattle', 'david@example.com', '2025-03-02');

    INSERT OR IGNORE INTO products (id, name, category, price) VALUES
        (1, 'Laptop Pro 14', 'Electronics', 1499.00),
        (2, 'Noise Canceling Headphones', 'Electronics', 299.00),
        (3, 'Standing Desk', 'Furniture', 499.00),
        (4, 'Mechanical Keyboard', 'Electronics', 129.00),
        (5, 'Office Chair', 'Furniture', 349.00);

    INSERT OR IGNORE INTO orders (id, customer_id, order_date, status, total_amount) VALUES
        (1, 1, '2025-03-10', 'shipped', 1798.00),
        (2, 2, '2025-03-14', 'processing', 499.00),
        (3, 1, '2025-03-20', 'delivered', 129.00),
        (4, 3, '2025-03-28', 'delivered', 648.00),
        (5, 4, '2025-04-02', 'cancelled', 349.00);

    INSERT OR IGNORE INTO order_items (id, order_id, product_id, quantity, unit_price) VALUES
        (1, 1, 1, 1, 1499.00),
        (2, 1, 2, 1, 299.00),
        (3, 2, 3, 1, 499.00),
        (4, 3, 4, 1, 129.00),
        (5, 4, 2, 1, 299.00),
        (6, 4, 4, 1, 129.00),
        (7, 4, 5, 1, 220.00),
        (8, 5, 5, 1, 349.00);
    """

    with engine.begin() as connection:
        for statement in schema_sql.split(";"):
            stmt = statement.strip()
            if stmt:
                connection.execute(text(stmt))
        for statement in seed_sql.split(";"):
            stmt = statement.strip()
            if stmt:
                connection.execute(text(stmt))
