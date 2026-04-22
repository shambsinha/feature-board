import pytest
from app import create_app
from models import init_db, User

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SECRET_KEY'] = 'test-secret-key'
    app.config['SESSION_TYPE'] = 'filesystem'
    
    with app.app_context():
        Session = init_db('sqlite:///:memory:')
        app.config['SESSION_DB'] = Session
        yield app

@pytest.fixture
def client(app):
    return app.test_client()

def test_register_success(client):
    response = client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data['username'] == 'testuser'
    assert data['email'] == 'test@example.com'
    assert 'password' not in data
    assert 'password_hash' not in data

def test_register_duplicate_username(client):
    client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test1@example.com',
        'password': 'password123'
    })
    response = client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test2@example.com',
        'password': 'password123'
    })
    assert response.status_code == 400
    assert 'already exists' in response.get_json()['error']

def test_register_short_password(client):
    response = client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': '123'
    })
    assert response.status_code == 400

def test_register_short_username(client):
    response = client.post('/api/auth/register', json={
        'username': 'ab',
        'email': 'test@example.com',
        'password': 'password123'
    })
    assert response.status_code == 400

def test_login_success(client):
    client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'
    })
    response = client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'password123'
    })
    assert response.status_code == 200
    data = response.get_json()
    assert data['username'] == 'testuser'
    assert data['email'] == 'test@example.com'

def test_login_invalid_email(client):
    response = client.post('/api/auth/login', json={
        'email': 'nonexistent@example.com',
        'password': 'password123'
    })
    assert response.status_code == 401

def test_login_invalid_password(client):
    client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'
    })
    response = client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'wrongpassword'
    })
    assert response.status_code == 401

def test_logout(client):
    client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'
    })
    client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'password123'
    })
    response = client.post('/api/auth/logout')
    assert response.status_code == 200

def test_get_current_user_authenticated(client):
    register_response = client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123'
    })
    user_id = register_response.get_json()['id']
    
    login_response = client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'password123'
    })
    
    response = client.get('/api/auth/me')
    assert response.status_code == 200
    data = response.get_json()
    assert data['id'] == user_id
    assert data['username'] == 'testuser'

def test_get_current_user_not_authenticated(client):
    response = client.get('/api/auth/me')
    assert response.status_code == 401
