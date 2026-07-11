import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

# Import the FastAPI app
from api.index import app

client = TestClient(app)

@patch("api.index.get_neon_connection")
def test_root_endpoint(mock_get_conn):
    # Mocking connection is not strictly necessary for '/' since it doesn't use the DB,
    # but good to have in case middleware or startup events get triggered.
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "FastAPI app with Neon DB is running"}

@patch("api.index.get_neon_connection")
def test_health_check_healthy(mock_get_conn):
    # Setup mock connection and cursor
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.fetchone.return_value = (1,)
    mock_get_conn.return_value = mock_conn

    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "database": "connected"}
    mock_get_conn.assert_called_once()
    mock_conn.cursor.assert_called_once()
    mock_cursor.execute.assert_called_with("SELECT 1")

@patch("api.index.get_neon_connection")
def test_health_check_unhealthy(mock_get_conn):
    # Simulate DB connection failure
    mock_get_conn.side_effect = Exception("Connection timeout")

    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "unhealthy", 
        "database": "disconnected", 
        "error": "Connection timeout"
    }
