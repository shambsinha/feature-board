import pytest
from app import create_app
from models import init_db, User, FeatureRequest, Vote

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

@pytest.fixture
def test_feature_request(client, test_user):
    response = client.post('/api/feature-requests/', json={
        'title': 'Test Feature',
        'description': 'Test Description',
        'user_id': test_user
    })
    return response.get_json()['id']

def test_create_vote_success(client, test_user, test_feature_request):
    response = client.post('/api/votes/', json={
        'user_id': test_user,
        'feature_request_id': test_feature_request
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data['user_id'] == test_user
    assert data['feature_request_id'] == test_feature_request

def test_create_vote_duplicate(client, test_user, test_feature_request):
    client.post('/api/votes/', json={
        'user_id': test_user,
        'feature_request_id': test_feature_request
    })
    
    response = client.post('/api/votes/', json={
        'user_id': test_user,
        'feature_request_id': test_feature_request
    })
    assert response.status_code == 400
    assert 'already voted' in response.get_json()['error']

def test_create_vote_user_not_found(client, test_feature_request):
    response = client.post('/api/votes/', json={
        'user_id': 999,
        'feature_request_id': test_feature_request
    })
    assert response.status_code == 404

def test_create_vote_feature_not_found(client, test_user):
    response = client.post('/api/votes/', json={
        'user_id': test_user,
        'feature_request_id': 999
    })
    assert response.status_code == 404

def test_get_votes_for_feature(client, test_user, test_feature_request):
    client.post('/api/votes/', json={
        'user_id': test_user,
        'feature_request_id': test_feature_request
    })
    
    response = client.get(f'/api/votes/feature/{test_feature_request}')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
