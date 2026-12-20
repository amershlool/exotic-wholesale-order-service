"""Stores orders and customer credit in a SQLite file (see config.orders_db)."""

import sqlite3

from app import clock, config
from app.pricing import to_cents


class CreditLimit(Exception):
    """This credit would take the customer above the most they may hold."""


def connect():
    connection = sqlite3.connect(config.orders_db())
    connection.row_factory = sqlite3.Row
    return connection


def init():
    """Create the tables if they are not there yet."""
    connection = connect()
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id       TEXT NOT NULL,
            request_id        TEXT NOT NULL,
            status            TEXT NOT NULL,      -- 'confirmed' or 'cancelled'
            provider_order_id TEXT NOT NULL,
            total             REAL NOT NULL,      -- what the order costs
            charged           REAL NOT NULL,      -- what the customer has paid for it
            created_at        TEXT NOT NULL       -- 2026-11-03T14:02:11Z
        );
        CREATE TABLE IF NOT EXISTS order_lines (
            order_id   INTEGER NOT NULL REFERENCES orders (id),
            sku        TEXT NOT NULL,
            quantity   INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            line_total REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS credits (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            amount      REAL NOT NULL,
            note        TEXT NOT NULL,
            created_at  TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS provider_wait (
            until REAL NOT NULL                   -- do not call the provider before this moment (Unix time)
        );
        """
    )
    # Order numbers start at 1001.
    if connection.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0:
        connection.execute("DELETE FROM sqlite_sequence WHERE name = 'orders'")
        connection.execute("INSERT INTO sqlite_sequence (name, seq) VALUES ('orders', 1000)")
    connection.commit()
    connection.close()


# --- Orders ----------------------------------------------------------------------

def save_order(customer_id, request_id, provider_order_id, lines, total, charged):
    """Insert a confirmed order with its lines and return its id. charged is what the provider billed."""
    connection = connect()
    cursor = connection.execute(
        "INSERT INTO orders (customer_id, request_id, status, provider_order_id, total, charged, created_at)"
        " VALUES (?, ?, 'confirmed', ?, ?, ?, ?)",
        (customer_id, request_id, provider_order_id, total, charged, clock.timestamp()),
    )
    order_id = cursor.lastrowid
    for line in lines:
        connection.execute(
            "INSERT INTO order_lines (order_id, sku, quantity, unit_price, line_total) VALUES (?, ?, ?, ?, ?)",
            (order_id, line["sku"], line["quantity"], line["unit_price"], line["line_total"]),
        )
    connection.commit()
    connection.close()
    return order_id


def get_order(order_id):
    """The order with this id, or None."""
    connection = connect()
    row = connection.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    order = to_order(connection, row)
    connection.close()
    return order


def find_order(customer_id, request_id):
    """The order this customer already made with this request_id, or None."""
    connection = connect()
    row = connection.execute(
        "SELECT * FROM orders WHERE customer_id = ? AND request_id = ?"
        # Old duplicates are cancelled, not deleted: prefer the order that still counts.
        " ORDER BY status = 'cancelled', id LIMIT 1",
        (customer_id, request_id),
    ).fetchone()
    order = to_order(connection, row)
    connection.close()
    return order


def orders_of_customer(customer_id):
    """All of a customer's orders, oldest first."""
    connection = connect()
    rows = connection.execute(
        "SELECT * FROM orders WHERE customer_id = ? ORDER BY id", (customer_id,)
    ).fetchall()
    orders = [to_order(connection, row) for row in rows]
    connection.close()
    return orders


def all_orders():
    """Every order, oldest first."""
    connection = connect()
    rows = connection.execute("SELECT * FROM orders ORDER BY id").fetchall()
    orders = [to_order(connection, row) for row in rows]
    connection.close()
    return orders


def orders_on(date):
    """The orders placed on a date (text like 2026-11-03), oldest first."""
    connection = connect()
    rows = connection.execute(
        "SELECT * FROM orders WHERE substr(created_at, 1, 10) = ? ORDER BY id", (date,)
    ).fetchall()
    orders = [to_order(connection, row) for row in rows]
    connection.close()
    return orders


def mark_cancelled(order_id):
    """The order is cancelled and the customer has their money back."""
    connection = connect()
    connection.execute("UPDATE orders SET status = 'cancelled', charged = 0 WHERE id = ?", (order_id,))
    connection.commit()
    connection.close()


def update_prices(order_id, lines, total):
    """Store corrected prices for an order. The products and quantities stay the same."""
    connection = connect()
    for line in lines:
        connection.execute(
            "UPDATE order_lines SET unit_price = ?, line_total = ? WHERE order_id = ? AND sku = ?",
            (line["unit_price"], line["line_total"], order_id, line["sku"]),
        )
    connection.execute("UPDATE orders SET total = ? WHERE id = ?", (total, order_id))
    connection.commit()
    connection.close()


def set_charged(order_id, charged):
    connection = connect()
    connection.execute("UPDATE orders SET charged = ? WHERE id = ?", (charged, order_id))
    connection.commit()
    connection.close()


def to_order(connection, row):
    if row is None:
        return None
    lines = connection.execute(
        "SELECT sku, quantity, unit_price, line_total FROM order_lines WHERE order_id = ? ORDER BY rowid",
        (row["id"],),
    ).fetchall()
    return {
        "order_id": row["id"],
        "customer_id": row["customer_id"],
        "request_id": row["request_id"],
        "status": row["status"],
        "provider_order_id": row["provider_order_id"],
        "created_at": row["created_at"],
        "lines": [dict(line) for line in lines],
        "total": row["total"],
        "charged": row["charged"],
    }


# --- Waiting for the provider ------------------------------------------------------
# Kept in the database so that a restart, or a second copy of the service, respects it too.

def save_provider_wait(until):
    connection = connect()
    connection.execute("DELETE FROM provider_wait")
    connection.execute("INSERT INTO provider_wait (until) VALUES (?)", (until,))
    connection.commit()
    connection.close()


def provider_wait_until():
    connection = connect()
    row = connection.execute("SELECT COALESCE(MAX(until), 0) FROM provider_wait").fetchone()
    connection.close()
    return row[0]


# --- Customer credit ---------------------------------------------------------------

def add_credit(customer_id, amount, note):
    """Give a customer credit to spend in the shop. Returns the new balance, or raises CreditLimit."""
    connection = connect()
    connection.execute("BEGIN IMMEDIATE")  # nobody else can add credit between the check and the insert
    rows = connection.execute("SELECT amount FROM credits WHERE customer_id = ?", (customer_id,)).fetchall()
    if sum(to_cents(row["amount"]) for row in rows) + to_cents(amount) > config.MAX_CREDIT_CENTS:
        connection.close()
        raise CreditLimit()
    connection.execute(
        "INSERT INTO credits (customer_id, amount, note, created_at) VALUES (?, ?, ?, ?)",
        (customer_id, amount, note, clock.timestamp()),
    )
    connection.commit()
    connection.close()
    return credit_balance(customer_id)


def credit_balance(customer_id):
    connection = connect()
    row = connection.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM credits WHERE customer_id = ?", (customer_id,)
    ).fetchone()
    connection.close()
    return round(row[0], 2)


def credit_balances():
    """Every customer's shop credit, as {customer_id: balance}."""
    connection = connect()
    rows = connection.execute("SELECT customer_id, SUM(amount) FROM credits GROUP BY customer_id").fetchall()
    connection.close()
    return {row[0]: round(row[1], 2) for row in rows}
