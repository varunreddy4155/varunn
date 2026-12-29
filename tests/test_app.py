import pytest
from app import create_app

@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": str(tmp_path / "test.db")})
    return app.test_client()

def test_enrollment_and_listing(client):
    response = client.post("/students", data={"student_id": "S001", "name": "Asha", "email": "asha@example.org", "college": "Example College", "year": "3", "subjects": ["Database Management Systems", "Operating Systems"]}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Asha" in response.data
    assert b"Database Management Systems" in response.data
    assert b"Operating Systems" in response.data

def test_reject_subject_from_other_year(client):
    response = client.post("/students", data={"student_id": "S002", "name": "Bala", "email": "bala@example.org", "college": "Example College", "year": "1", "subjects": ["Machine Learning"]}, follow_redirects=True)
    assert b"Enter valid student details" in response.data
    assert b"No students enrolled yet" in response.data

def test_health(client):
    assert client.get("/health").json == {"status": "ok"}
