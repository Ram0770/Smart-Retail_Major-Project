from flask import Flask, request, jsonify, render_template
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import json
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64

app = Flask(__name__)

# Global variables for ML models and data
sales_model = None
inventory_model = None
sales_data = []
inventory_data = []

def initialize_models():
    global sales_model, inventory_model
    try:
        # Try to load existing models
        sales_model = joblib.load('models/sales_model.pkl')
        inventory_model = joblib.load('models/inventory_model.pkl')
    except:
        # Initialize new models if none exist
        sales_model = RandomForestRegressor(n_estimators=100, random_state=42)
        inventory_model = RandomForestRegressor(n_estimators=100, random_state=42)

def prepare_sales_features(data):
    """Prepare features for sales prediction"""
    features = []
    for item in data:
        features.append([
            item['day_of_week'],
            item['month'],
            item['is_holiday'],
            item['price'],
            item['discount']
        ])
    return np.array(features)

def prepare_inventory_features(data):
    """Prepare features for inventory prediction"""
    features = []
    for item in data:
        features.append([
            item['current_stock'],
            item['days_since_restock'],
            item['avg_daily_sales'],
            item['season']
        ])
    return np.array(features)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/predict/sales', methods=['POST'])
def predict_sales():
    try:
        data = request.json
        features = prepare_sales_features([data])
        prediction = sales_model.predict(features)[0]
        return jsonify({
            'success': True,
            'prediction': float(prediction),
            'confidence': float(sales_model.score(features, [data['actual_sales']]))
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/predict/inventory', methods=['POST'])
def predict_inventory():
    try:
        data = request.json
        features = prepare_inventory_features([data])
        prediction = inventory_model.predict(features)[0]
        return jsonify({
            'success': True,
            'prediction': float(prediction),
            'confidence': float(inventory_model.score(features, [data['actual_usage']]))
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/train/sales', methods=['POST'])
def train_sales_model():
    try:
        data = request.json['data']
        X = prepare_sales_features(data)
        y = np.array([item['actual_sales'] for item in data])
        
        # Split data for training
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Train model
        global sales_model
        sales_model = RandomForestRegressor(n_estimators=100, random_state=42)
        sales_model.fit(X_train, y_train)
        
        # Save model
        joblib.dump(sales_model, 'models/sales_model.pkl')
        
        return jsonify({
            'success': True,
            'score': float(sales_model.score(X_test, y_test))
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/train/inventory', methods=['POST'])
def train_inventory_model():
    try:
        data = request.json['data']
        X = prepare_inventory_features(data)
        y = np.array([item['actual_usage'] for item in data])
        
        # Split data for training
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Train model
        global inventory_model
        inventory_model = RandomForestRegressor(n_estimators=100, random_state=42)
        inventory_model.fit(X_train, y_train)
        
        # Save model
        joblib.dump(inventory_model, 'models/inventory_model.pkl')
        
        return jsonify({
            'success': True,
            'score': float(inventory_model.score(X_test, y_test))
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/analytics/sales', methods=['GET'])
def get_sales_analytics():
    try:
        # Generate sales trend visualization
        plt.figure(figsize=(10, 6))
        sns.lineplot(data=pd.DataFrame(sales_data), x='date', y='sales')
        plt.title('Sales Trend Analysis')
        plt.xticks(rotation=45)
        
        # Save plot to base64 string
        img = io.BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight')
        img.seek(0)
        plot_url = base64.b64encode(img.getvalue()).decode()
        
        # Calculate key metrics
        df = pd.DataFrame(sales_data)
        metrics = {
            'total_sales': float(df['sales'].sum()),
            'avg_daily_sales': float(df['sales'].mean()),
            'max_sales': float(df['sales'].max()),
            'min_sales': float(df['sales'].min()),
            'sales_trend': plot_url
        }
        
        return jsonify({
            'success': True,
            'metrics': metrics
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/analytics/inventory', methods=['GET'])
def get_inventory_analytics():
    try:
        # Generate inventory level visualization
        plt.figure(figsize=(10, 6))
        sns.lineplot(data=pd.DataFrame(inventory_data), x='date', y='stock_level')
        plt.title('Inventory Level Analysis')
        plt.xticks(rotation=45)
        
        # Save plot to base64 string
        img = io.BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight')
        img.seek(0)
        plot_url = base64.b64encode(img.getvalue()).decode()
        
        # Calculate key metrics
        df = pd.DataFrame(inventory_data)
        metrics = {
            'current_stock': float(df['stock_level'].iloc[-1]),
            'avg_stock_level': float(df['stock_level'].mean()),
            'stock_turnover': float(df['stock_level'].std()),
            'inventory_trend': plot_url
        }
        
        return jsonify({
            'success': True,
            'metrics': metrics
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/data/sales', methods=['POST'])
def add_sales_data():
    try:
        data = request.json
        sales_data.append(data)
        return jsonify({'success': True, 'message': 'Sales data added successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/data/inventory', methods=['POST'])
def add_inventory_data():
    try:
        data = request.json
        inventory_data.append(data)
        return jsonify({'success': True, 'message': 'Inventory data added successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    # Create models directory if it doesn't exist
    import os
    if not os.path.exists('models'):
        os.makedirs('models')
    
    # Initialize ML models
    initialize_models()
    
    # Run the Flask app
    app.run(debug=True) 