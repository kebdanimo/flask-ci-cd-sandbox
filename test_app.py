import pytest
from app import app, db, Task


@pytest.fixture
def client():
    
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()
    

def test_get_all_tasks_empty(client):
    
    response = client.get('/api/tasks')
    assert response.status_code == 200
    assert response.get_json() == []
    

    
    