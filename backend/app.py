from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os
from datetime import datetime, timezone

app = Flask(__name__)
CORS(app)

# Database configuration
# Use PostgreSQL if available, otherwise fallback to SQLite for testing
database_url = os.environ.get('DATABASE_URL')
if database_url:
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    # Use SQLite for local testing
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'stock': self.stock,
            'created_at': self.created_at.isoformat()
        }

# Routes
@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Flask Web Application</title>
    </head>
    <body>
        <h1>Flask Web Application</h1>
        <p>Welcome to our Flask API!</p>
        <p><a href="/api/docs">API Documentation</a></p>
    </body>
    </html>
    '''

@app.route('/api/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])

@app.route('/api/users', methods=['POST'])
def create_user():
    try:
        data = request.get_json()
        if not data or 'username' not in data or 'email' not in data:
            return jsonify({'error': 'Missing required fields: username, email'}), 400
        
        # Validate username
        if not data['username'] or len(data['username'].strip()) == 0:
            return jsonify({'error': 'Username cannot be empty'}), 400
        
        # Validate email format
        email = data['email'].strip()
        if not email or '@' not in email or '.' not in email.split('@')[-1]:
            return jsonify({'error': 'Invalid email format'}), 400
        
        user = User(username=data['username'].strip(), email=email)
        db.session.add(user)
        db.session.commit()
        return jsonify(user.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@app.route('/api/users/<int:id>', methods=['GET'])
def get_user(id):
    user = User.query.get_or_404(id)
    return jsonify(user.to_dict())

@app.route('/api/users/<int:id>', methods=['PUT'])
def update_user(id):
    try:
        user = User.query.get_or_404(id)
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        user.username = data.get('username', user.username)
        user.email = data.get('email', user.email)
        db.session.commit()
        return jsonify(user.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@app.route('/api/users/<int:id>', methods=['DELETE'])
def delete_user(id):
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'User deleted successfully'})

@app.route('/api/products', methods=['GET'])
def get_products():
    products = Product.query.all()
    return jsonify([product.to_dict() for product in products])

@app.route('/api/products', methods=['POST'])
def create_product():
    try:
        data = request.get_json()
        if not data or 'name' not in data or 'price' not in data:
            return jsonify({'error': 'Missing required fields: name, price'}), 400
        
        if not data['name'] or data['price'] < 0:
            return jsonify({'error': 'Invalid data: name cannot be empty, price must be non-negative'}), 400
        
        product = Product(
            name=data['name'],
            description=data.get('description', ''),
            price=data['price'],
            stock=data.get('stock', 0)
        )
        db.session.add(product)
        db.session.commit()
        return jsonify(product.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@app.route('/api/products/<int:id>', methods=['GET'])
def get_product(id):
    product = Product.query.get_or_404(id)
    return jsonify(product.to_dict())

@app.route('/api/products/<int:id>', methods=['PUT'])
def update_product(id):
    try:
        product = Product.query.get_or_404(id)
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        product.name = data.get('name', product.name)
        product.description = data.get('description', product.description)
        product.price = data.get('price', product.price)
        product.stock = data.get('stock', product.stock)
        db.session.commit()
        return jsonify(product.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@app.route('/api/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': 'Product deleted successfully'})

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now(timezone.utc).isoformat()})

@app.route('/api/docs', methods=['GET'])
def api_docs():
    return jsonify({
        'endpoints': [
            {'method': 'GET', 'path': '/', 'description': 'Homepage'},
            {'method': 'GET', 'path': '/api/health', 'description': 'Health check'},
            {'method': 'GET', 'path': '/api/docs', 'description': 'API documentation'},
            {'method': 'GET', 'path': '/api/users', 'description': 'Get all users'},
            {'method': 'POST', 'path': '/api/users', 'description': 'Create a new user'},
            {'method': 'GET', 'path': '/api/users/<id>', 'description': 'Get user by ID'},
            {'method': 'PUT', 'path': '/api/users/<id>', 'description': 'Update user'},
            {'method': 'DELETE', 'path': '/api/users/<id>', 'description': 'Delete user'},
            {'method': 'GET', 'path': '/api/products', 'description': 'Get all products'},
            {'method': 'POST', 'path': '/api/products', 'description': 'Create a new product'},
            {'method': 'GET', 'path': '/api/products/<id>', 'description': 'Get product by ID'},
            {'method': 'PUT', 'path': '/api/products/<id>', 'description': 'Update product'},
            {'method': 'DELETE', 'path': '/api/products/<id>', 'description': 'Delete product'}
        ]
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)