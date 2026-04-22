import pytest
from app import create_app
from models import init_db, User, FeatureRequest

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

@pytest.fixture
def test_user(client):
    response = client.post('/api/users/', json={
        'username': 'testuser',
        'email': 'test@example.com'
    })
    return response.get_json()['id']

def test_create_feature_request_success(client, test_user):
    response = client.post('/api/feature-requests/', json={
        'title': 'New Feature',
        'description': 'This is a great feature',
        'user_id': test_user
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data['title'] == 'New Feature'
    assert data['status'] == 'open'

def test_create_feature_request_empty_title(client, test_user):
    response = client.post('/api/feature-requests/', json={
        'title': '',
        'description': 'This is a great feature',
        'user_id': test_user
    })
    assert response.status_code == 400

def test_create_feature_request_invalid_status(client, test_user):
    response = client.post('/api/feature-requests/', json={
        'title': 'New Feature',
        'description': 'This is a great feature',
        'user_id': test_user,
        'status': 'invalid_status'
    })
    assert response.status_code == 400

def test_create_feature_request_user_not_found(client):
    response = client.post('/api/feature-requests/', json={
        'title': 'New Feature',
        'description': 'This is a great feature',
        'user_id': 999
    })
    assert response.status_code == 404

def test_get_feature_requests(client, test_user):
    client.post('/api/feature-requests/', json={
        'title': 'Feature 1',
        'description': 'Description 1',
        'user_id': test_user
    })
    client.post('/api/feature-requests/', json={
        'title': 'Feature 2',
        'description': 'Description 2',
        'user_id': test_user
    })
    
    response = client.get('/api/feature-requests/')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 2

def test_update_feature_request_success(client, test_user):
    create_response = client.post('/api/feature-requests/', json={
        'title': 'Original Title',
        'description': 'Original Description',
        'user_id': test_user
    })
    fr_id = create_response.get_json()['id']
    
    response = client.put(f'/api/feature-requests/{fr_id}', json={
        'status': 'in_progress'
    })
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'in_progress'

def test_update_feature_request_not_found(client):
    response = client.put('/api/feature-requests/999', json={
        'status': 'in_progress'
    })
    assert response.status_code == 404
