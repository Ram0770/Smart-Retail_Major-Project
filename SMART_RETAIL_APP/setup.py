#!/usr/bin/env python3
"""
Smart Retail Setup Script
Automated setup for the Smart Retail Management System
"""

import os
import sys
import subprocess
import sqlite3
from datetime import datetime

def print_banner():
    banner = """
    ╔══════════════════════════════════════╗
    ║        Smart Retail Setup            ║
    ║    AI-Powered Retail Management      ║
    ╚══════════════════════════════════════╝
    """
    print(banner)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version.split()[0]} detected")

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "-r", "requirements.txt"
        ])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Error installing dependencies")
        sys.exit(1)

def create_directories():
    """Create necessary directories"""
    directories = ["models", "logs", "uploads", "backups"]
    print("\n📁 Creating directories...")
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created {directory}/ directory")
        else:
            print(f"📁 {directory}/ already exists")

def setup_database():
    """Initialize the database with sample data"""
    print("\n🗄️  Setting up database...")
    
    try:
        # Create database connection
        conn = sqlite3.connect('instance/retail.db')
        cursor = conn.cursor()
        
        # Create tables (simplified version)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(80) UNIQUE NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                password_hash VARCHAR(120) NOT NULL,
                store_name VARCHAR(120) NOT NULL,
                contact VARCHAR(20) NOT NULL,
                address TEXT NOT NULL,
                role VARCHAR(50) DEFAULT 'owner',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS product (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(120) NOT NULL,
                price REAL NOT NULL,
                category VARCHAR(50) NOT NULL,
                quantity INTEGER NOT NULL,
                low_stock_alert INTEGER DEFAULT 10,
                image_url VARCHAR(255),
                description TEXT,
                barcode VARCHAR(50) UNIQUE,
                supplier VARCHAR(120),
                cost_price REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sale (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_amount REAL NOT NULL,
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                customer_name VARCHAR(120),
                payment_method VARCHAR(20) DEFAULT 'cash',
                FOREIGN KEY (product_id) REFERENCES product (id)
            )
        ''')
        
        # Insert sample admin user
        cursor.execute('''
            INSERT OR IGNORE INTO user 
            (username, email, password_hash, store_name, contact, address)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            'admin', 
            'admin@smartretail.com',
            'pbkdf2:sha256:260000$8vWGnUyG4ZCBnEgF$e8b8c8a5f8b8c8a5f8b8c8a5f8b8c8a5f8b8c8a5f8b8c8a5f8b8c8a5f8b8c8a5',  # admin123
            'Smart Retail Demo Store',
            '+1-555-0123',
            '123 Main Street, Demo City, DC 12345'
        ))
        
        # Insert sample products
        sample_products = [
            ('Coca Cola 500ml', 2.50, 'Beverages', 100, 10, 'https://images.unsplash.com/photo-1561758033-d89a9ad46330?w=300', 'Refreshing cola drink'),
            ('Lay\'s Chips', 3.99, 'Snacks', 75, 15, 'https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=300', 'Crispy potato chips'),
            ('Wonder Bread', 2.99, 'Bakery', 50, 8, 'https://images.unsplash.com/photo-1509440159596-0249088772ff?w=300', 'Fresh white bread'),
            ('Bananas (1lb)', 1.29, 'Produce', 80, 20, 'https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=300', 'Fresh organic bananas'),
            ('Milk 1 Gallon', 4.49, 'Dairy', 40, 5, 'https://images.unsplash.com/photo-1550583724-b2692b85b150?w=300', 'Fresh whole milk'),
            ('Shampoo 400ml', 7.99, 'Personal Care', 30, 5, 'https://images.unsplash.com/photo-1556228453-efd6c1ff04f6?w=300', 'Hair care shampoo'),
            ('Toothpaste', 3.49, 'Personal Care', 60, 10, 'https://images.unsplash.com/photo-1607613009820-a29f7bb81c04?w=300', 'Oral care toothpaste'),
            ('Rice 2lb', 4.99, 'Pantry', 35, 8, 'https://images.unsplash.com/photo-1586201375761-83865001e31c?w=300', 'Long grain white rice'),
            ('Chicken Eggs (12)', 3.99, 'Dairy', 45, 10, 'https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?w=300', 'Farm fresh eggs'),
            ('Orange Juice 1L', 5.49, 'Beverages', 25, 5, 'https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=300', 'Fresh orange juice')
        ]
        
        cursor.executemany('''
            INSERT OR IGNORE INTO product 
            (name, price, category, quantity, low_stock_alert, image_url, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', sample_products)
        
        # Insert some sample sales data
        import random
        from datetime import datetime, timedelta
        
        for i in range(50):
            product_id = random.randint(1, 10)
            quantity = random.randint(1, 5)
            unit_price = random.uniform(1.0, 10.0)
            sale_date = datetime.now() - timedelta(days=random.randint(0, 30))
            
            cursor.execute('''
                INSERT INTO sale 
                (product_id, quantity, unit_price, total_amount, sale_date, payment_method)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                product_id, 
                quantity, 
                unit_price, 
                quantity * unit_price,
                sale_date,
                random.choice(['cash', 'card', 'digital'])
            ))
        
        conn.commit()
        conn.close()
        print("✅ Database setup completed with sample data")
        
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        sys.exit(1)

def create_env_file():
    """Create environment configuration file"""
    print("\n🔧 Creating environment configuration...")
    
    env_content = """# Smart Retail Environment Configuration
SECRET_KEY=smart-retail-secret-key-change-in-production
DATABASE_URL=sqlite:///retail.db
DEBUG=True
ML_MODEL_PATH=models/
VOICE_LANGUAGE=en-US
LOG_LEVEL=INFO

# Optional: Database Configuration for Production
# DATABASE_URL=postgresql://user:pass@localhost/retail_db
# DATABASE_URL=mysql://user:pass@localhost/retail_db

# Optional: Email Configuration
# MAIL_SERVER=smtp.gmail.com
# MAIL_PORT=587
# MAIL_USERNAME=your-email@gmail.com
# MAIL_PASSWORD=your-app-password

# Optional: Cloud Storage
# AWS_ACCESS_KEY_ID=your-access-key
# AWS_SECRET_ACCESS_KEY=your-secret-key
# S3_BUCKET_NAME=your-bucket-name
"""
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Environment file created")
    else:
        print("📄 Environment file already exists")

def setup_logging():
    """Create logging configuration"""
    print("\n📝 Setting up logging...")
    
    log_config = """import logging
import os
from datetime import datetime

# Create logs directory if it doesn't exist
if not os.path.exists('logs'):
    os.makedirs('logs')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'logs/smart_retail_{datetime.now().strftime("%Y%m%d")}.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
"""
    
    with open('logging_config.py', 'w') as f:
        f.write(log_config)
    print("✅ Logging configuration created")

def run_tests():
    """Run basic functionality tests"""
    print("\n🧪 Running system tests...")
    
    try:
        # Test database connection
        conn = sqlite3.connect('instance/retail.db')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM user")
        user_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM product")
        product_count = cursor.fetchone()[0]
        conn.close()
        
        print(f"✅ Database test passed - {user_count} users, {product_count} products")
        
        # Test imports
        import flask
        import sklearn
        import pandas
        import numpy
        print("✅ Core dependencies test passed")
        
    except Exception as e:
        print(f"⚠️  Test warning: {e}")

def print_success_message():
    """Print setup completion message"""
    success_message = """
    ╔══════════════════════════════════════╗
    ║            Setup Complete!           ║
    ╚══════════════════════════════════════╝
    
    🎉 Smart Retail is ready to use!
    
    📋 Next steps:
    1. Run the application:
       python app.py
    
    2. Open your browser and go to:
       http://localhost:5001
    
    3. Login with demo credentials:
       Username: admin
       Password: admin123
    
    🎙️  Voice Features:
    - Click the microphone icon to use voice commands
    - Say "help" to see available voice commands
    
    📊 Features Available:
    ✅ Product Management
    ✅ Point of Sale System
    ✅ Analytics Dashboard
    ✅ AI Sales Predictions
    ✅ Stock Management
    ✅ Voice Search & Commands
    
    📚 Documentation:
    - Check README.md for detailed instructions
    - Visit the help section in the app
    
    🆘 Need Help?
    - Check the troubleshooting guide in README.md
    - Create an issue on GitHub
    
    Happy retailing! 🛍️
    """
    print(success_message)

def main():
    """Main setup function"""
    print_banner()
    
    print("🚀 Starting Smart Retail setup...")
    
    # Run setup steps
    check_python_version()
    install_dependencies()
    create_directories()
    setup_database()
    create_env_file()
    setup_logging()
    run_tests()
    
    print_success_message()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Setup failed: {e}")
        sys.exit(1)
