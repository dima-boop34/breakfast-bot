import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "bot.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                items_json TEXT NOT NULL,
                total REAL NOT NULL,
                status TEXT DEFAULT 'new',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS menu_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                active INTEGER DEFAULT 1
            )
        """)
        conn.commit()


def get_menu_items():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, name, price FROM menu_items WHERE active = 1 ORDER BY id"
        ).fetchall()
        return [{"id": r["id"], "name": r["name"], "price": r["price"]} for r in rows]


def add_menu_item(name: str, price: float) -> int:
    with get_conn() as conn:
        cursor = conn.execute(
            "INSERT INTO menu_items (name, price) VALUES (?, ?)", (name, price)
        )
        conn.commit()
        return cursor.lastrowid


def delete_menu_item(item_id: int):
    with get_conn() as conn:
        conn.execute("UPDATE menu_items SET active = 0 WHERE id = ?", (item_id,))
        conn.commit()


def reset_menu_to_default():
    with get_conn() as conn:
        conn.execute("DELETE FROM menu_items")
        defaults = [
            ("Блинчики со сметаной", 250),
            ("Сырники", 280),
            ("Яичница с тостами", 220),
            ("Овсянка с ягодами", 200),
            ("Тосты с авокадо", 320),
            ("Каша с бананом", 180),
        ]
        for name, price in defaults:
            conn.execute("INSERT INTO menu_items (name, price) VALUES (?, ?)", (name, price))
        conn.commit()


def update_menu_item_price(item_id: int, price: float):
    with get_conn() as conn:
        conn.execute("UPDATE menu_items SET price = ? WHERE id = ?", (price, item_id))
        conn.commit()


def update_menu_item_name(item_id: int, name: str):
    with get_conn() as conn:
        conn.execute("UPDATE menu_items SET name = ? WHERE id = ?", (name, item_id))
        conn.commit()


def add_order(name: str, phone: str, items_json: str, total: float) -> int:
    with get_conn() as conn:
        cursor = conn.execute(
            "INSERT INTO orders (customer_name, customer_phone, items_json, total) VALUES (?, ?, ?, ?)",
            (name, phone, items_json, total),
        )
        conn.commit()
        return cursor.lastrowid


def get_orders(limit: int = 50):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM orders ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()


def get_order_by_id(order_id: int):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM orders WHERE id = ?", (order_id,)
        ).fetchone()

