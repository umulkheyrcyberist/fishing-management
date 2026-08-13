import pytest
from app import create_app, db
from models.user import User


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()

        admin = User(username='admin', email='admin@test.com', full_name='Admin', role='OWNER')
        admin.set_password('Admin@12345')
        db.session.add(admin)
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_client(client):
    client.post('/auth/login', data={'username': 'admin', 'password': 'Admin@12345'}, follow_redirects=True)
    return client