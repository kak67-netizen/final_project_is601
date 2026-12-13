import secrets
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv(
        "JWT_SECRET_KEY", secrets.token_urlsafe(32)
    )

    with TestClient(app) as test_client:
        yield test_client


def create_user_headers(client):
    username = f"stats_{uuid4().hex[:10]}"
    email = f"{username}@example.com"
    password = "TestPassword123!"

    registration = client.post(
        "/register",
        json={
            "username": username,
            "email": email,
            "password": password,
        },
    )

    assert registration.status_code == 201

    login = client.post(
        "/login",
        json={"email": email, "password": password},
    )

    assert login.status_code == 200

    token = login.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_statistics_empty_history(client):
    headers = create_user_headers(client)

    response = client.get(
        "/calculations/statistics",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_calculations"] == 0
    assert response.json()["average_result"] is None


def test_statistics_with_saved_calculations(client):
    headers = create_user_headers(client)

    calculations = [
        {"a": 10, "b": 5, "type": "Add"},
        {"a": 8, "b": 2, "type": "Multiply"},
        {"a": 6, "b": 4, "type": "Add"},
    ]

    for calculation in calculations:
        response = client.post(
            "/calculations",
            json=calculation,
            headers=headers,
        )

        assert response.status_code == 201

    response = client.get(
        "/calculations/statistics",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_calculations"] == 3
    assert data["average_a"] == 8.0
    assert data["average_b"] == 3.67
    assert data["average_result"] == 13.67
    assert data["most_used_operation"] == "Add"
    assert data["operation_breakdown"] == {
        "Add": 2,
        "Sub": 0,
        "Multiply": 1,
        "Divide": 0,
    }


def test_statistics_user_isolation(client):
    first_user = create_user_headers(client)
    second_user = create_user_headers(client)

    response = client.post(
        "/calculations",
        json={"a": 10, "b": 5, "type": "Add"},
        headers=first_user,
    )

    assert response.status_code == 201

    first_stats = client.get(
        "/calculations/statistics",
        headers=first_user,
    )

    second_stats = client.get(
        "/calculations/statistics",
        headers=second_user,
    )

    assert first_stats.status_code == 200
    assert second_stats.status_code == 200

    assert first_stats.json()["total_calculations"] == 1
    assert second_stats.json()["total_calculations"] == 0


def test_statistics_rejects_unauthorized_requests(client):
    response = client.get("/calculations/statistics")

    assert response.status_code == 401

    response = client.get(
        "/calculations/statistics",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_statistics_updates_after_edit_and_delete(client):
    headers = create_user_headers(client)

    created = client.post(
        "/calculations",
        json={"a": 10, "b": 5, "type": "Add"},
        headers=headers,
    )

    assert created.status_code == 201

    calculation_id = created.json()["id"]
    url = f"/calculations/{calculation_id}"

    edited = client.put(
        url,
        json={"a": 10, "b": 5, "type": "Multiply"},
        headers=headers,
    )

    assert edited.status_code == 200

    response = client.get(
        "/calculations/statistics",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["average_result"] == 50.0
    assert response.json()["most_used_operation"] == "Multiply"

    deleted = client.delete(url, headers=headers)

    assert deleted.status_code == 204

    response = client.get(
        "/calculations/statistics",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_calculations"] == 0
    assert response.json()["average_result"] is None