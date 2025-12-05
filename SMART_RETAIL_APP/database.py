import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import json

class Database:
    def __init__(self, db_name='retail.db'):
        self.db_name = db_name
        self.init_db()

    def get_db_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        conn = self.get_db_connection()
        cursor = conn.cursor()

        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                store_name TEXT,
                contact TEXT,
                email TEXT,
                address TEXT
            )
        ''')

        # Create products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                category TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                low_stock_alert INTEGER NOT NULL,
                image TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create sales table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                quantity INTEGER NOT NULL,
                total_amount REAL NOT NULL,
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')

        # Create inventory_log table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inventory_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                quantity_change INTEGER NOT NULL,
                change_type TEXT NOT NULL,
                change_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')

        conn.commit()
        conn.close()

    # User Management
    def create_user(self, username, password, role='store_admin', store_name=None, contact=None, email=None, address=None):
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()
            hashed_password = generate_password_hash(password)
            cursor.execute('''
                INSERT INTO users (username, password, role, store_name, contact, email, address)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (username, hashed_password, role, store_name, contact, email, address))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()

    def verify_user(self, username, password):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            return dict(user)
        return None

    def get_user_details(self, username):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None

    # Product Management
    def add_product(self, name, price, category, quantity, low_stock_alert, image):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO products (name, price, category, quantity, low_stock_alert, image)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, price, category, quantity, low_stock_alert, image))
        product_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return product_id

    def update_product(self, product_id, name, price, category, quantity, low_stock_alert, image):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE products 
            SET name = ?, price = ?, category = ?, quantity = ?, low_stock_alert = ?, image = ?
            WHERE id = ?
        ''', (name, price, category, quantity, low_stock_alert, image, product_id))
        conn.commit()
        conn.close()

    def get_product(self, product_id):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
        product = cursor.fetchone()
        conn.close()
        return dict(product) if product else None

    def get_all_products(self):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM products')
        products = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return products

    def get_products_by_category(self, category):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM products WHERE category = ?', (category,))
        products = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return products

    def search_products(self, query):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM products 
            WHERE name LIKE ? OR category LIKE ?
        ''', (f'%{query}%', f'%{query}%'))
        products = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return products

    def update_stock(self, product_id, quantity_change, change_type='sale'):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        # Update product quantity
        cursor.execute('''
            UPDATE products 
            SET quantity = quantity + ? 
            WHERE id = ?
        ''', (quantity_change, product_id))
        
        # Log inventory change
        cursor.execute('''
            INSERT INTO inventory_log (product_id, quantity_change, change_type)
            VALUES (?, ?, ?)
        ''', (product_id, quantity_change, change_type))
        
        conn.commit()
        conn.close()

    def get_low_stock_products(self):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM products 
            WHERE quantity <= low_stock_alert
        ''')
        products = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return products

    # Sales Management
    def record_sale(self, product_id, quantity, total_amount):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        # Record sale
        cursor.execute('''
            INSERT INTO sales (product_id, quantity, total_amount)
            VALUES (?, ?, ?)
        ''', (product_id, quantity, total_amount))
        
        # Update stock
        self.update_stock(product_id, -quantity, 'sale')
        
        conn.commit()
        conn.close()

    def get_sales_analytics(self, days=30):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                SUM(total_amount) as total_sales,
                AVG(total_amount) as avg_sales,
                MAX(total_amount) as max_sales,
                MIN(total_amount) as min_sales,
                COUNT(*) as total_transactions
            FROM sales 
            WHERE sale_date >= datetime('now', ?)
        ''', (f'-{days} days',))
        analytics = dict(cursor.fetchone())
        conn.close()
        return analytics

    def get_inventory_analytics(self):
        conn = self.get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                SUM(quantity) as total_stock,
                AVG(quantity) as avg_stock,
                COUNT(CASE WHEN quantity <= low_stock_alert THEN 1 END) as low_stock_items
            FROM products
        ''')
        analytics = dict(cursor.fetchone())
        conn.close()
        return analytics 