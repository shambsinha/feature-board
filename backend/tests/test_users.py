import pytest
from app import create_app
from models import init_db, User

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        Session = init_db('sqlite:///:memory:')
        app.config['SESSION'] = Session
        yield app

@pytest.fixture
def client(app):
    return app.test_client()

def test_create_user_success(client):
    response = client.post('/api/users/', json={
        'username': 'testuser',
        'email': 'test@example.com'
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data['username'] == 'testuser'
    assert data['email'] == 'test@example.com'
    assert 'id' in data

def test_create_user_duplicate_username(client):
    client.post('/api/users/', json={
        'username': 'testuser',
        'email': 'test1@example.com'
    })
    response = client.post('/api/users/', json={
        'username': 'testuser',
        'email': 'test2@example.com'
    })
    assert response.status_code == 400
    assert 'already exists' in response.get_json()['error']

def test_create_user_invalid_email(client):
    response = client.post('/api/users/', json={
        'username': 'testuser',
        'email': 'invalid-email'
    })
    assert response.status_code == 400
    assert 'Invalid input' in response.get_json()['error']

def test_create_user_missing_fields(client):
    response = client.post('/api/users/', json={
        'username': 'testuser'
    })
    assert response.status_code == 400

def test_get_user_success(client):
    create_response = client.post('/api/users/', json={
        'username': 'testuser',
        'email': 'test@example.com'
    })
    user_id = create_response.get_json()['id']
    
    response = client.get(f'/api/users/{user_id}')
    assert response.status_code == 200
    data = response.get_json()
    assert data['username'] == 'testuser'

def test_get_user_not_found(client):
    response = client.get('/api/users/999')
    assert response.status_code == 404
