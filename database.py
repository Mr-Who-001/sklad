"""SQLite storage and CSV reporting for the warehouse application."""

import csv
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path


class WarehouseError(ValueError):
    """An invalid warehouse operation."""


def nonnegative_integer(value, label, minimum=0):
    try:
        number = int(value)
    except (ValueError, TypeError) as exc:
        raise WarehouseError(f'{label}: введите целое число') from exc
    if number < minimum or number > 2**63 - 1:
        raise WarehouseError(f'{label}: недопустимое значение')
    return number


def product_name(value):
    name = value.strip()
    if not name:
        raise WarehouseError('Введите название товара')
    if name.isdecimal():
        raise WarehouseError('Название не должно состоять только из цифр (они используются для ID)')
    return name


class Warehouse:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as conn:
            conn.executescript('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY,
                    Productname TEXT NOT NULL UNIQUE,
                    Quantityofgoods INTEGER NOT NULL CHECK (Quantityofgoods >= 0),
                    Priceperunit INTEGER NOT NULL CHECK (Priceperunit >= 0),
                    Productphoto BLOB
                );
                CREATE TABLE IF NOT EXISTS privoz (
                    "id operation" INTEGER PRIMARY KEY,
                    Productname TEXT NOT NULL,
                    Date TEXT NOT NULL,
                    Quantity INTEGER NOT NULL CHECK (Quantity > 0),
                    "Total amount" INTEGER NOT NULL CHECK ("Total amount" >= 0)
                );
                CREATE TABLE IF NOT EXISTS otvoz (
                    "id operation" INTEGER PRIMARY KEY,
                    Productname TEXT NOT NULL,
                    Date TEXT NOT NULL,
                    Quantity INTEGER NOT NULL CHECK (Quantity > 0),
                    "Total amount" INTEGER NOT NULL CHECK ("Total amount" >= 0)
                );
            ''')

    @contextmanager
    def connection(self):
        conn = sqlite3.connect(self.path)
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    @staticmethod
    def _find(conn, identifier):
        identifier = identifier.strip()
        if not identifier:
            raise WarehouseError('Введите ID или название товара')
        if identifier.isdecimal():
            row = conn.execute('SELECT id, Productname, Quantityofgoods, Priceperunit FROM products WHERE id = ?',
                               (nonnegative_integer(identifier, 'ID', 1),)).fetchone()
        else:
            row = conn.execute('SELECT id, Productname, Quantityofgoods, Priceperunit FROM products WHERE Productname = ?',
                               (identifier,)).fetchone()
        if row is None:
            raise WarehouseError('Товар не найден')
        return row

    def add_product(self, name, quantity, price, photo=None):
        name = product_name(name)
        quantity = nonnegative_integer(quantity, 'Количество')
        price = nonnegative_integer(price, 'Цена')
        try:
            with self.connection() as conn:
                conn.execute('INSERT INTO products (Productname, Quantityofgoods, Priceperunit, Productphoto) VALUES (?, ?, ?, ?)',
                             (name, quantity, price, photo))
        except sqlite3.IntegrityError as exc:
            raise WarehouseError('Товар с таким названием уже существует') from exc

    def delete_product(self, identifier):
        with self.connection() as conn:
            conn.execute('BEGIN IMMEDIATE')
            product = self._find(conn, identifier)
            conn.execute('DELETE FROM products WHERE id = ?', (product[0],))

    def rename_product(self, identifier, new_name):
        new_name = product_name(new_name)
        try:
            with self.connection() as conn:
                conn.execute('BEGIN IMMEDIATE')
                product = self._find(conn, identifier)
                conn.execute('UPDATE products SET Productname = ? WHERE id = ?', (new_name, product[0]))
        except sqlite3.IntegrityError as exc:
            raise WarehouseError('Данное название уже занято') from exc

    def change_price(self, identifier, price):
        price = nonnegative_integer(price, 'Цена')
        with self.connection() as conn:
            conn.execute('BEGIN IMMEDIATE')
            product = self._find(conn, identifier)
            conn.execute('UPDATE products SET Priceperunit = ? WHERE id = ?', (price, product[0]))

    def move_stock(self, identifier, quantity, operation_date, incoming):
        quantity = nonnegative_integer(quantity, 'Количество', 1)
        try:
            operation_date = date.fromisoformat(operation_date).isoformat()
        except ValueError as exc:
            raise WarehouseError('Некорректная дата операции') from exc
        # Lock before reading the balance; commit the balance and history together.
        with self.connection() as conn:
            conn.execute('BEGIN IMMEDIATE')
            product_id, name, balance, price = self._find(conn, identifier)
            new_balance = balance + quantity if incoming else balance - quantity
            if new_balance < 0:
                raise WarehouseError(f'Недостаточно товара на складе (остаток: {balance})')
            total = quantity * price
            if new_balance > 2**63 - 1 or total > 2**63 - 1:
                raise WarehouseError('Слишком большое значение')
            conn.execute('UPDATE products SET Quantityofgoods = ? WHERE id = ?', (new_balance, product_id))
            table = 'privoz' if incoming else 'otvoz'
            conn.execute(f'INSERT INTO {table} (Productname, Date, Quantity, "Total amount") VALUES (?, ?, ?, ?)',
                         (name, operation_date, quantity, total))

    def products(self):
        with self.connection() as conn:
            return conn.execute('SELECT id, Productname, Quantityofgoods, Priceperunit FROM products ORDER BY id').fetchall()

    def export_report(self, destination):
        # Read all sections from a single consistent snapshot.
        with self.connection() as conn:
            conn.execute('BEGIN')
            incoming = conn.execute('SELECT * FROM privoz ORDER BY "id operation"').fetchall()
            outgoing = conn.execute('SELECT * FROM otvoz ORDER BY "id operation"').fetchall()
            products = conn.execute('SELECT id, Productname, Quantityofgoods, Priceperunit FROM products ORDER BY id').fetchall()
        with Path(destination).open('w', encoding='utf-8-sig', newline='') as file:
            writer = csv.writer(file, delimiter=';')
            for title, rows in [('Прибыло:', incoming), ('Убыло:', outgoing)]:
                writer.writerow([title])
                writer.writerow(['ID операции', 'Название товара', 'Количество товара', 'Общая стоимость', 'Дата'])
                for operation_id, name, day, quantity, total in rows:
                    writer.writerow([operation_id, csv_text(name), quantity, total, day])
                writer.writerow([])
            writer.writerow(['Товары на складе:'])
            writer.writerow(['ID', 'Название товара', 'Количество товара', 'Цена', 'Итоговая стоимость'])
            for product_id, name, quantity, price in products:
                writer.writerow([product_id, csv_text(name), quantity, price, quantity * price])


def csv_text(value):
    """Prevent spreadsheet programs from interpreting product names as formulas."""
    return "'" + value if value.lstrip().startswith(('=', '+', '-', '@')) or value.startswith(('\t', '\r', '\n')) else value
