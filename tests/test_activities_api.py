import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def client(monkeypatch):
    # Arrange
    test_activities = {
        "Robotics Club": {
            "description": "Build robots",
            "schedule": "Fridays",
            "max_participants": 3,
            "participants": ["existing@school.edu"],
        }
    }
    monkeypatch.setattr(app_module, "activities", test_activities)

    with TestClient(app_module.app) as test_client:
        yield test_client


def test_get_activities_returns_activity_data(client):
    # Arrange
    expected_activities = {
        "Robotics Club": {
            "description": "Build robots",
            "schedule": "Fridays",
            "max_participants": 3,
            "participants": ["existing@school.edu"],
        }
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_adds_participant(client):
    # Arrange
    email = "new@school.edu"

    # Act
    response = client.post(
        "/activities/Robotics%20Club/signup",
        params={"email": email},
    )
    updated_activities = client.get("/activities").json()

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for Robotics Club"
    }
    assert updated_activities["Robotics Club"]["participants"] == [
        "existing@school.edu",
        email,
    ]


def test_signup_rejects_duplicate_participant(client):
    # Arrange
    email = "existing@school.edu"

    # Act
    response = client.post(
        "/activities/Robotics%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student already signed up for this activity"
    }


def test_signup_rejects_unknown_activity(client):
    # Arrange
    email = "new@school.edu"

    # Act
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_removes_participant(client):
    # Arrange
    email = "existing@school.edu"

    # Act
    response = client.delete(
        "/activities/Robotics%20Club/signup",
        params={"email": email},
    )
    updated_activities = client.get("/activities").json()

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from Robotics Club"
    }
    assert updated_activities["Robotics Club"]["participants"] == []


def test_unregister_rejects_unknown_participant(client):
    # Arrange
    email = "not-registered@school.edu"

    # Act
    response = client.delete(
        "/activities/Robotics%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    email = "existing@school.edu"

    # Act
    response = client.delete(
        "/activities/Unknown%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
