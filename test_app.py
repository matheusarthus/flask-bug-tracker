import pytest
from app import app, db
from models import Bug
from datetime import datetime

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()

def test_update_status_success(client):
    # Setup: Create a bug
    with app.app_context():
        bug = Bug(title="Test Bug", status="To Do")
        db.session.add(bug)
        db.session.commit()
        bug_id = bug.id

    # Act: Change status to 'In Progress'
    response = client.post(f'/update_status/{bug_id}', data={'status': 'In Progress'}, follow_redirects=True)
    
    # Assert
    assert response.status_code == 200
    with app.app_context():
        updated_bug = Bug.query.get(bug_id)
        assert updated_bug.status == 'In Progress'
        assert updated_bug.completion_date is None

def test_update_status_to_done_sets_completion_date(client):
    # Setup: Create a bug
    with app.app_context():
        bug = Bug(title="Test Bug", status="To Do")
        db.session.add(bug)
        db.session.commit()
        bug_id = bug.id

    # Act: Change status to 'Done'
    response = client.post(f'/update_status/{bug_id}', data={'status': 'Done'}, follow_redirects=True)
    
    # Assert
    assert response.status_code == 200
    with app.app_context():
        updated_bug = Bug.query.get(bug_id)
        assert updated_bug.status == 'Done'
        assert updated_bug.completion_date is not None
        assert isinstance(updated_bug.completion_date, datetime)

def test_update_status_away_from_done_clears_completion_date(client):
    # Setup: Create a bug already 'Done'
    with app.app_context():
        bug = Bug(title="Test Bug", status="Done", completion_date=datetime.utcnow())
        db.session.add(bug)
        db.session.commit()
        bug_id = bug.id

    # Act: Change status back to 'In Progress'
    response = client.post(f'/update_status/{bug_id}', data={'status': 'In Progress'}, follow_redirects=True)
    
    # Assert
    assert response.status_code == 200
    with app.app_context():
        updated_bug = Bug.query.get(bug_id)
        assert updated_bug.status == 'In Progress'
        assert updated_bug.completion_date is None
