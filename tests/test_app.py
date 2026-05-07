import pytest
from copy import deepcopy
from urllib.parse import quote

from fastapi.testclient import TestClient
from src.app import app, activities

BASE_ACTIVITIES = deepcopy(activities)

client = TestClient(app)


def activity_signup_path(activity_name: str) -> str:
    encoded_name = quote(activity_name, safe="")
    return f"/activities/{encoded_name}/signup"


@pytest.fixture(autouse=True)
def reset_activities():
    activities.clear()
    activities.update(deepcopy(BASE_ACTIVITIES))


def test_get_activities_returns_existing_activities():
    # Arrange
    expected_activity = "Chess Club"

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert expected_activity in data
    assert data[expected_activity]["description"] == "Learn strategies and compete in chess tournaments"


def test_signup_new_participant_adds_participant():
    # Arrange
    activity = "Chess Club"
    email = "newstudent@mergington.edu"

    # Act
    response = client.post(f"{activity_signup_path(activity)}?email={email}")

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for {activity}"
    assert email in client.get("/activities").json()[activity]["participants"]


def test_signup_duplicate_participant_returns_bad_request():
    # Arrange
    activity = "Chess Club"
    email = "duplicate@mergington.edu"
    client.post(f"{activity_signup_path(activity)}?email={email}")

    # Act
    duplicate_response = client.post(f"{activity_signup_path(activity)}?email={email}")

    # Assert
    assert duplicate_response.status_code == 400
    assert duplicate_response.json()["detail"] == "Student already signed up"
    participants = client.get("/activities").json()[activity]["participants"]
    assert participants.count(email) == 1


def test_unregister_participant_removes_participant():
    # Arrange
    activity = "Programming Class"
    email = "removeme@mergington.edu"
    client.post(f"{activity_signup_path(activity)}?email={email}")

    # Act
    response = client.delete(f"{activity_signup_path(activity)}?email={email}")

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Unregistered {email} from {activity}"
    assert email not in client.get("/activities").json()[activity]["participants"]


def test_unregister_nonexistent_participant_returns_bad_request():
    # Arrange
    activity = "Gym Class"
    email = "missing@mergington.edu"

    # Act
    response = client.delete(f"{activity_signup_path(activity)}?email={email}")

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student not signed up"
