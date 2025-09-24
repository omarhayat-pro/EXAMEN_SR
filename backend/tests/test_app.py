import pytest
import json
from app import app, db, User, Product
import uuid

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Add test data with unique identifiers
            unique_id = str(uuid.uuid4())[:8]
            user = User(username=f'testuser_{unique_id}', email=f'test_{unique_id}@example.com')
            db.session.add(user)
            
            product = Product(name=f'Test Product {unique_id}', price=99.99, description='Test Description')
            db.session.add(product)
            
            db.session.commit()
        yield client
        # Cleanup after tests
        with app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

@pytest.fixture(scope='function')
def clean_client():
    """Fixture that ensures a clean database for each test"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Add fresh test data with unique identifiers for each test
            unique_id = str(uuid.uuid4())[:8]
            user = User(username=f'testuser_{unique_id}', email=f'test_{unique_id}@example.com')
            db.session.add(user)
            
            product = Product(name=f'Test Product {unique_id}', price=99.99, description='Test Description')
            db.session.add(product)
            
            db.session.commit()
        yield client
        # Cleanup after tests
        with app.app_context():
            db.session.remove()
            db.drop_all()
            db.engine.dispose()

def test_health_check(clean_client):
    """Test the health check endpoint"""
    response = clean_client.get('/api/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'

def test_get_users(clean_client):
    """Test getting all users"""
    response = clean_client.get('/api/users')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 1
    assert 'testuser_' in data[0]['username']
    assert '@example.com' in data[0]['email']

def test_get_user_by_id(clean_client):
    """Test getting a user by ID"""
    response = clean_client.get('/api/users/1')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'testuser_' in data['username']
    assert '@example.com' in data['email']

def test_create_user(clean_client):
    """Test creating a new user"""
    new_user = {
        'username': 'newuser',
        'email': 'newuser@example.com'
    }
    response = clean_client.post('/api/users',
                          data=json.dumps(new_user),
                          content_type='application/json')
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['username'] == 'newuser'
    assert data['email'] == 'newuser@example.com'

def test_update_user(clean_client):
    """Test updating a user"""
    updated_user = {
        'username': 'updateduser',
        'email': 'updated@example.com'
    }
    response = clean_client.put('/api/users/1',
                         data=json.dumps(updated_user),
                         content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['username'] == 'updateduser'
    assert data['email'] == 'updated@example.com'

def test_delete_user(clean_client):
    """Test deleting a user"""
    response = clean_client.delete('/api/users/1')
    assert response.status_code == 200
    
    # Verify user is deleted
    response = clean_client.get('/api/users/1')
    assert response.status_code == 404

def test_get_products(clean_client):
    """Test getting all products"""
    response = clean_client.get('/api/products')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 1
    assert 'Test Product' in data[0]['name']
    assert data[0]['price'] == 99.99

def test_get_product_by_id(clean_client):
    """Test getting a product by ID"""
    response = clean_client.get('/api/products/1')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'Test Product' in data['name']
    assert data['price'] == 99.99

def test_create_product(clean_client):
    """Test creating a new product"""
    new_product = {
        'name': 'New Product',
        'price': 149.99,
        'description': 'New Product Description'
    }
    response = clean_client.post('/api/products',
                          data=json.dumps(new_product),
                          content_type='application/json')
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['name'] == 'New Product'
    assert data['price'] == 149.99

def test_update_product(clean_client):
    """Test updating a product"""
    updated_product = {
        'name': 'Updated Product',
        'price': 199.99,
        'description': 'Updated Description'
    }
    response = clean_client.put('/api/products/1',
                         data=json.dumps(updated_product),
                         content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['name'] == 'Updated Product'
    assert data['price'] == 199.99

def test_delete_product(clean_client):
    """Test deleting a product"""
    response = clean_client.delete('/api/products/1')
    assert response.status_code == 200
    
    # Verify product is deleted
    response = clean_client.get('/api/products/1')
    assert response.status_code == 404

def test_get_nonexistent_user(clean_client):
    """Test getting a non-existent user"""
    response = clean_client.get('/api/users/999')
    assert response.status_code == 404

def test_get_nonexistent_product(clean_client):
    """Test getting a non-existent product"""
    response = clean_client.get('/api/products/999')
    assert response.status_code == 404

def test_create_user_with_invalid_data(clean_client):
    """Test creating a user with invalid data"""
    invalid_user = {
        'username': '',  # Empty username
        'email': 'invalid-email'  # Invalid email format
    }
    response = clean_client.post('/api/users',
                          data=json.dumps(invalid_user),
                          content_type='application/json')
    assert response.status_code == 400

def test_create_product_with_invalid_data(clean_client):
    """Test creating a product with invalid data"""
    invalid_product = {
        'name': '',  # Empty name
        'price': -10,  # Negative price
        'description': 'Test Description'
    }
    response = clean_client.post('/api/products',
                          data=json.dumps(invalid_product),
                          content_type='application/json')
    assert response.status_code == 400

def test_homepage(clean_client):
    """Test the homepage endpoint"""
    response = clean_client.get('/')
    assert response.status_code == 200
    assert b'Flask Web Application' in response.data

def test_api_docs(clean_client):
    """Test the API documentation endpoint"""
    response = clean_client.get('/api/docs')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'endpoints' in data
    assert len(data['endpoints']) > 0