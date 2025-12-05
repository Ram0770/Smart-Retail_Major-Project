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

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///enhanced_retail.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Enhanced Database Models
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

# Enhanced ML Models Manager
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
        """Train enhanced sales prediction model"""
        if not training_data or len(training_data) < 10:
            return False
            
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
        joblib.dump(self.sales_model, 'models/enhanced_sales_model.pkl')
        
        return {'mse': mse, 'r2_score': r2}
    
    def predict_sales(self, features):
        """Predict sales using trained model"""
        if self.sales_model is None:
            try:
                self.sales_model = joblib.load('models/enhanced_sales_model.pkl')
            except:
                # Use simple prediction based on historical average
                return {
                    'prediction': features.get('historical_sales_avg', 10) * np.random.uniform(0.8, 1.2),
                    'confidence': 0.7,
                    'feature_importance': None
                }
        
        try:
            X = self.prepare_sales_features([