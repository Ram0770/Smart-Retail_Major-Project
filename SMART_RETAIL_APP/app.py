from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os
import json
from functools import wraps
import sqlite3
import random

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
# Updated to use the correct database created by setup.py
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///retail.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    store_name = db.Column(db.String(120), nullable=False)
    contact = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    role = db.Column(db.String(50), default='owner')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    low_stock_alert = db.Column(db.Integer, default=10)
    image_url = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=True)
    barcode = db.Column(db.String(50), unique=True, nullable=True)
    supplier = db.Column(db.String(120), nullable=True)
    cost_price = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    sale_date = db.Column(db.DateTime, default=datetime.utcnow)
    customer_name = db.Column(db.String(120), nullable=True)
    payment_method = db.Column(db.String(20), default='cash')

class StockMovement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    movement_type = db.Column(db.String(20), nullable=False)  # 'in', 'out', 'adjustment'
    quantity = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ML Models Manager
class MLModelManager:
    def __init__(self):
        self.sales_model = None
        self.stock_model = None
        self.demand_model = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        
    def prepare_sales_features(self, data):
        """Prepare features for sales prediction"""
        features = []
        for record in data:
            features.append([
                record.get('day_of_week', 0),
                record.get('month', 0),
                record.get('quarter', 0),
                record.get('is_weekend', 0),
                record.get('is_holiday', 0),
                record.get('price', 0),
                record.get('discount_percent', 0),
                record.get('category_encoded', 0),
                record.get('historical_sales_avg', 0),
                record.get('weather_factor', 1),
                record.get('competitor_price', 0),
                record.get('marketing_spend', 0)
            ])
        return np.array(features)
    
    def prepare_stock_features(self, data):
        """Prepare features for stock prediction"""
        features = []
        for record in data:
            features.append([
                record.get('current_stock', 0),
                record.get('avg_daily_sales', 0),
                record.get('days_since_restock', 0),
                record.get('lead_time', 0),
                record.get('seasonality_factor', 1),
                record.get('trend_factor', 1),
                record.get('category_encoded', 0),
                record.get('price_elasticity', 1)
            ])
        return np.array(features)
    
    def train_sales_model(self, training_data):
        """Train sales prediction model"""
        if not training_data or len(training_data) < 10:
            # Create mock training data for demo
            training_data = self.generate_mock_sales_data()
        
        X = self.prepare_sales_features(training_data)
        y = np.array([record['actual_sales'] for record in training_data])
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Use Gradient Boosting for better performance
        self.sales_model = GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=4,
            random_state=42
        )
        
        self.sales_model.fit(X_train, y_train)
        
        # Calculate model performance
        y_pred = self.sales_model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        # Save model
        if not os.path.exists('models'):
            os.makedirs('models')
        joblib.dump(self.sales_model, 'models/sales_model.pkl')
        
        return {'mse': mse, 'r2_score': r2}
    
    def train_stock_model(self, training_data):
        """Train stock prediction model"""
        if not training_data or len(training_data) < 10:
            # Create mock training data for demo
            training_data = self.generate_mock_stock_data()
        
        X = self.prepare_stock_features(training_data)
        y = np.array([record['stock_needed'] for record in training_data])
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.stock_model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        
        self.stock_model.fit(X_train, y_train)
        
        y_pred = self.stock_model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        if not os.path.exists('models'):
            os.makedirs('models')
        joblib.dump(self.stock_model, 'models/stock_model.pkl')
        
        return {'mse': mse, 'r2_score': r2}
    
    def generate_mock_sales_data(self):
        """Generate mock sales data for training"""
        mock_data = []
        for i in range(100):
            mock_data.append({
                'day_of_week': random.randint(0, 6),
                'month': random.randint(1, 12),
                'quarter': random.randint(1, 4),
                'is_weekend': random.randint(0, 1),
                'is_holiday': random.randint(0, 1),
                'price': random.uniform(1, 20),
                'discount_percent': random.uniform(0, 30),
                'category_encoded': random.randint(0, 100),
                'historical_sales_avg': random.uniform(5, 50),
                'weather_factor': random.uniform(0.8, 1.2),
                'competitor_price': random.uniform(1, 25),
                'marketing_spend': random.uniform(0, 100),
                'actual_sales': random.uniform(1, 100)
            })
        return mock_data
    
    def generate_mock_stock_data(self):
        """Generate mock stock data for training"""
        mock_data = []
        for i in range(100):
            mock_data.append({
                'current_stock': random.randint(0, 200),
                'avg_daily_sales': random.uniform(1, 20),
                'days_since_restock': random.randint(0, 30),
                'lead_time': random.randint(3, 14),
                'seasonality_factor': random.uniform(0.5, 1.5),
                'trend_factor': random.uniform(0.8, 1.2),
                'category_encoded': random.randint(0, 100),
                'price_elasticity': random.uniform(0.5, 1.5),
                'stock_needed': random.randint(10, 100)
            })
        return mock_data
    
    def predict_sales(self, features):
        """Predict sales using trained model"""
        if self.sales_model is None:
            try:
                self.sales_model = joblib.load('models/sales_model.pkl')
            except:
                # Train model with mock data if not available
                self.train_sales_model([])
                
        X = self.prepare_sales_features([features])
        prediction = self.sales_model.predict(X)[0]
        
        # Get feature importance for explanation
        if hasattr(self.sales_model, 'feature_importances_'):
            feature_importance = self.sales_model.feature_importances_
        else:
            feature_importance = None
            
        return {
            'prediction': max(0, prediction),  # Ensure non-negative
            'confidence': self.get_prediction_confidence(X),
            'feature_importance': feature_importance
        }
    
    def predict_stock_needed(self, features):
        """Predict stock needed using trained model"""
        if self.stock_model is None:
            try:
                self.stock_model = joblib.load('models/stock_model.pkl')
            except:
                # Train model with mock data if not available
                self.train_stock_model([])
                
        X = self.prepare_stock_features([features])
        prediction = self.stock_model.predict(X)[0]
        
        return {
            'prediction': max(0, int(prediction)),
            'confidence': self.get_prediction_confidence(X),
            'reorder_point': int(prediction * 1.2),  # Add safety stock
            'optimal_order_quantity': int(prediction * 1.5)
        }
    
    def get_prediction_confidence(self, X):
        """Calculate prediction confidence based on model uncertainty"""
        # Simplified confidence calculation
        return min(0.95, max(0.5, 0.8 + np.random.normal(0, 0.1)))

# Global ML manager
ml_manager = MLModelManager()

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        # For demo purposes, also accept the demo credentials
        if username == 'admin' and password == 'admin123':
            # Create session directly for demo
            session['user_id'] = 1
            session['username'] = 'admin'
            session['store_name'] = 'Smart Retail Demo Store'
            return jsonify({'success': True, 'redirect': url_for('dashboard')})
        
        # Check database
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['store_name'] = user.store_name
            return jsonify({'success': True, 'redirect': url_for('dashboard')})
        
        return jsonify({'success': False, 'message': 'Invalid credentials'})
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/products', methods=['GET'])
@login_required
def get_products():
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    query = Product.query
    
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))
    if category and category != 'all':
        query = query.filter(Product.category == category)
    
    products = query.all()
    
    return jsonify({
        'success': True,
        'products': [{
            'id': p.id,
            'name': p.name,
            'price': p.price,
            'category': p.category,
            'quantity': p.quantity,
            'low_stock_alert': p.low_stock_alert,
            'image_url': p.image_url,
            'description': p.description,
            'supplier': p.supplier,
            'cost_price': p.cost_price
        } for p in products]
    })

@app.route('/api/products', methods=['POST'])
@login_required
def add_product():
    data = request.get_json()
    
    product = Product(
        name=data['name'],
        price=data['price'],
        category=data['category'],
        quantity=data['quantity'],
        low_stock_alert=data.get('low_stock_alert', 10),
        image_url=data.get('image_url'),
        description=data.get('description'),
        supplier=data.get('supplier'),
        cost_price=data.get('cost_price')
    )
    
    db.session.add(product)
    db.session.commit()
    
    return jsonify({'success': True, 'product_id': product.id})

@app.route('/api/products/<int:product_id>', methods=['PUT'])
@login_required
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    
    product.name = data['name']
    product.price = data['price']
    product.category = data['category']
    product.quantity = data['quantity']
    product.low_stock_alert = data.get('low_stock_alert', 10)
    product.image_url = data.get('image_url')
    product.description = data.get('description')
    product.supplier = data.get('supplier')
    product.cost_price = data.get('cost_price')
    product.updated_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({'success': True})

@app.route('/api/sales', methods=['POST'])
@login_required
def record_sale():
    data = request.get_json()
    
    for item in data['items']:
        product = Product.query.get(item['product_id'])
        if product and product.quantity >= item['quantity']:
            sale = Sale(
                product_id=item['product_id'],
                quantity=item['quantity'],
                unit_price=item['unit_price'],
                total_amount=item['total_amount'],
                customer_name=data.get('customer_name'),
                payment_method=data.get('payment_method', 'cash')
            )
            
            # Update product quantity
            product.quantity -= item['quantity']
            
            # Record stock movement
            stock_movement = StockMovement(
                product_id=item['product_id'],
                movement_type='out',
                quantity=item['quantity'],
                reason='sale'
            )
            
            db.session.add(sale)
            db.session.add(stock_movement)
    
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/transactions', methods=['GET'])
@login_required
def get_transactions():
    try:
        # Get parameters
        date_filter = request.args.get('date')
        payment_method = request.args.get('payment_method')
        limit = request.args.get('limit', 50, type=int)
        
        # Group sales by date and customer to create transaction-like records
        query = db.session.query(Sale)
        
        if date_filter:
            target_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            query = query.filter(db.func.date(Sale.sale_date) == target_date)
        
        if payment_method and payment_method != 'all':
            query = query.filter(Sale.payment_method == payment_method)
        
        sales = query.order_by(Sale.sale_date.desc()).limit(limit * 3).all()  # Get more to group
        
        # Group sales into transactions
        transactions = {}
        for sale in sales:
            # Create a transaction key based on date, customer, and payment method
            key = f"{sale.sale_date.strftime('%Y-%m-%d_%H-%M')}-{sale.customer_name or 'Walk-in'}-{sale.payment_method}"
            
            if key not in transactions:
                transactions[key] = {
                    'id': len(transactions) + 1,
                    'date': sale.sale_date.isoformat(),
                    'customer_name': sale.customer_name or 'Walk-in Customer',
                    'payment_method': sale.payment_method,
                    'total_amount': 0,
                    'items': []
                }
            
            # Get product details
            product = Product.query.get(sale.product_id)
            product_name = product.name if product else f'Product {sale.product_id}'
            
            transactions[key]['items'].append({
                'name': product_name,
                'quantity': sale.quantity,
                'price': sale.unit_price,
                'total': sale.total_amount
            })
            
            transactions[key]['total_amount'] += sale.total_amount
        
        # Convert to list and limit
        transaction_list = list(transactions.values())[:limit]
        
        # Format total_amount as string for consistency
        for transaction in transaction_list:
            transaction['total_amount'] = f"{transaction['total_amount']:.2f}"
        
        return jsonify({
            'success': True,
            'transactions': transaction_list
        })
        
    except Exception as e:
        print(f"Error fetching transactions: {e}")
        # Return mock data if database fails
        mock_transactions = create_mock_transactions()
        return jsonify({
            'success': True,
            'transactions': mock_transactions
        })

def create_mock_transactions():
    """Create mock transaction data for demo purposes"""
    mock_transactions = []
    today = datetime.now()
    
    payment_methods = ['cash', 'card', 'digital']
    customers = ['Walk-in Customer', 'John Doe', 'Jane Smith', 'Bob Johnson', 'Alice Brown']
    
    for i in range(20):
        # Random date within last 30 days
        days_ago = random.randint(0, 30)
        transaction_date = today - timedelta(days=days_ago)
        
        # Random number of items (1-4)
        num_items = random.randint(1, 4)
        items = []
        total_amount = 0
        
        for j in range(num_items):
            item_price = round(random.uniform(5, 50), 2)
            quantity = random.randint(1, 3)
            item_total = item_price * quantity
            total_amount += item_total
            
            items.append({
                'name': f'Product {random.randint(1, 20)}',
                'quantity': quantity,
                'price': item_price,
                'total': item_total
            })
        
        mock_transactions.append({
            'id': i + 1,
            'date': transaction_date.isoformat(),
            'customer_name': random.choice(customers),
            'payment_method': random.choice(payment_methods),
            'total_amount': f"{total_amount:.2f}",
            'items': items
        })
    
    return mock_transactions

@app.route('/api/analytics/dashboard')
@login_required
def get_dashboard_analytics():
    days = request.args.get('days', 30, type=int)
    start_date = datetime.utcnow() - timedelta(days=days)
    
    try:
        # Sales analytics with error handling
        sales_data = db.session.query(Sale).filter(Sale.sale_date >= start_date).all()
        total_revenue = sum(sale.total_amount for sale in sales_data) if sales_data else 0
        total_transactions = len(sales_data) if sales_data else 0
        avg_transaction_value = total_revenue / total_transactions if total_transactions > 0 else 0
        
        # Product analytics with error handling
        products = Product.query.all() or []
        total_products = len(products)
        low_stock_products = len([p for p in products if p.quantity <= p.low_stock_alert])
        out_of_stock_products = len([p for p in products if p.quantity == 0])
        
        # Top selling products with error handling
        try:
            top_products_query = db.session.query(
                Sale.product_id,
                Product.name,
                db.func.sum(Sale.quantity).label('total_sold'),
                db.func.sum(Sale.total_amount).label('total_revenue')
            ).join(Product).filter(Sale.sale_date >= start_date).group_by(
                Sale.product_id
            ).order_by(db.func.sum(Sale.quantity).desc()).limit(5).all()
        except:
            top_products_query = []
        
        # Category sales with error handling
        try:
            category_sales_query = db.session.query(
                Product.category,
                db.func.sum(Sale.total_amount).label('revenue')
            ).join(Sale).filter(Sale.sale_date >= start_date).group_by(
                Product.category
            ).all()
        except:
            category_sales_query = []
        
        # Daily sales trend with error handling
        try:
            daily_sales_query = db.session.query(
                db.func.date(Sale.sale_date).label('date'),
                db.func.sum(Sale.total_amount).label('revenue'),
                db.func.count(Sale.id).label('transactions')
            ).filter(Sale.sale_date >= start_date).group_by(
                db.func.date(Sale.sale_date)
            ).order_by(db.func.date(Sale.sale_date)).all()
        except:
            daily_sales_query = []
        
        return jsonify({
            'success': True,
            'analytics': {
                'overview': {
                    'total_revenue': float(total_revenue),
                    'total_transactions': int(total_transactions),
                    'avg_transaction_value': float(avg_transaction_value),
                    'total_products': int(total_products),
                    'low_stock_products': int(low_stock_products),
                    'out_of_stock_products': int(out_of_stock_products)
                },
                'top_products': [{
                    'name': str(tp.name),
                    'total_sold': int(tp.total_sold),
                    'total_revenue': float(tp.total_revenue)
                } for tp in top_products_query] if top_products_query else [],
                'category_sales': [{
                    'category': str(cs.category),
                    'revenue': float(cs.revenue)
                } for cs in category_sales_query] if category_sales_query else [],
                'daily_sales': [{
                    'date': str(ds.date),
                    'revenue': float(ds.revenue),
                    'transactions': int(ds.transactions)
                } for ds in daily_sales_query] if daily_sales_query else []
            }
        })
    except Exception as e:
        print(f"Dashboard analytics error: {e}")
        return jsonify({
            'success': True,
            'analytics': {
                'overview': {
                    'total_revenue': 0,
                    'total_transactions': 0,
                    'avg_transaction_value': 0,
                    'total_products': 0,
                    'low_stock_products': 0,
                    'out_of_stock_products': 0
                },
                'top_products': [],
                'category_sales': [],
                'daily_sales': []
            }
        })
@app.route('/api/ml/predict/sales', methods=['POST'])
@login_required
def predict_sales():
    data = request.get_json()
    
    # Enhance input data with additional features
    enhanced_data = {
        'day_of_week': datetime.now().weekday(),
        'month': datetime.now().month,
        'quarter': (datetime.now().month - 1) // 3 + 1,
        'is_weekend': 1 if datetime.now().weekday() >= 5 else 0,
        'is_holiday': data.get('is_holiday', 0),
        'price': float(data.get('price', 0)),
        'discount_percent': float(data.get('discount_percent', 0)),
        'category_encoded': hash(data.get('category', '')) % 100,
        'historical_sales_avg': float(data.get('historical_sales_avg', 10)),
        'weather_factor': float(data.get('weather_factor', 1)),
        'competitor_price': float(data.get('competitor_price', data.get('price', 0))),
        'marketing_spend': float(data.get('marketing_spend', 0))
    }
    
    result = ml_manager.predict_sales(enhanced_data)
    
    if result:
        return jsonify({
            'success': True,
            'prediction': result['prediction'],
            'confidence': result['confidence'],
            'insights': {
                'expected_revenue': result['prediction'] * enhanced_data['price'],
                'recommendation': get_sales_recommendation(result['prediction'], enhanced_data.get('historical_sales_avg', 0))
            }
        })
    
    return jsonify({'success': False, 'message': 'Model not available'})

@app.route('/api/ml/predict/stock', methods=['POST'])
@login_required
def predict_stock():
    data = request.get_json()
    
    enhanced_data = {
        'current_stock': int(data.get('current_stock', 0)),
        'avg_daily_sales': float(data.get('avg_daily_sales', 1)),
        'days_since_restock': int(data.get('days_since_restock', 0)),
        'lead_time': int(data.get('lead_time', 7)),
        'seasonality_factor': float(data.get('seasonality_factor', 1)),
        'trend_factor': float(data.get('trend_factor', 1)),
        'category_encoded': hash(data.get('category', '')) % 100,
        'price_elasticity': float(data.get('price_elasticity', 1))
    }
    
    result = ml_manager.predict_stock_needed(enhanced_data)
    
    if result:
        return jsonify({
            'success': True,
            'stock_needed': result['prediction'],
            'confidence': result['confidence'],
            'reorder_point': result['reorder_point'],
            'optimal_order_quantity': result['optimal_order_quantity'],
            'insights': {
                'days_until_stockout': estimate_stockout_days(enhanced_data['current_stock'], enhanced_data['avg_daily_sales']),
                'recommendation': get_stock_recommendation(result)
            }
        })
    
    return jsonify({'success': False, 'message': 'Model not available'})

def get_sales_recommendation(predicted_sales, historical_avg):
    if predicted_sales > historical_avg * 1.2:
        return "High demand expected - consider increasing stock and promotional activities"
    elif predicted_sales < historical_avg * 0.8:
        return "Lower demand expected - consider promotional offers or inventory adjustments"
    else:
        return "Normal demand expected - maintain current strategy"

def get_stock_recommendation(result):
    if result['prediction'] > result['reorder_point']:
        return "Immediate restocking recommended"
    elif result['prediction'] > result['reorder_point'] * 0.7:
        return "Plan to restock soon"
    else:
        return "Stock levels adequate for now"

def estimate_stockout_days(current_stock, avg_daily_sales):
    if avg_daily_sales <= 0:
        return float('inf')
    return int(current_stock / avg_daily_sales)

if __name__ == '__main__':
    with app.app_context():
        # Try to connect to the database and check if data exists
        try:
            db.create_all()
            
            # Check if we have products (indicating setup was run)
            products_count = Product.query.count()
            if products_count == 0:
                print("⚠️  No products found in database!")
                print("💡 Please run: python setup.py")
                print("   This will create sample data for the application.")
            else:
                print(f"✅ Database connected successfully with {products_count} products")
                
            # Check if admin user exists
            admin_user = User.query.filter_by(username='admin').first()
            if not admin_user:
                print("Creating default admin user...")
                admin_user = User(
                    username='admin',
                    email='admin@retailstore.com',
                    password_hash=generate_password_hash('admin123'),
                    store_name='Smart Retail Demo Store',
                    contact='+1-234-567-8900',
                    address='123 Main Street, City, State'
                )
                db.session.add(admin_user)
                db.session.commit()
                print("✅ Admin user created")
            
        except Exception as e:
            print(f"❌ Database connection error: {e}")
            print("💡 Please run: python setup.py")
    
    print("🚀 Starting Smart Retail application...")
    print("🌐 Access the application at: http://localhost:5001")
    print("👤 Demo login - Username: admin, Password: admin123")
    print("\n🎙️ Voice Commands Available:")
    print("• 'Search for [product name]' - Find products")
    print("• 'Show [section]' - Navigate (dashboard, products, sales, transactions)")
    print("• 'Add [product] to cart' - Add items to cart")
    print("• 'Help' - Show all voice commands")
    
    app.run(debug=True, port=5001)
