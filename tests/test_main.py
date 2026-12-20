import json
import logging

import pytest
from fastapi.testclient import TestClient

from app.config import load_settings
from app.logging_config import JsonFormatter
from app.main import create_app


@pytest.fixture
def client():
    settings = load_settings(
        {
            "APP_ENV": "dev",
            "APP_VERSION": "1.2.3",
            "GIT_SHA": "abc123",
            "BUILD_TIME": "2026-12-17T00:00:00Z",
        }
    )
    return TestClient(create_app(settings))


def test_home_returns_welcome_message_and_environment(client):
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert "python-demo-app" in body["message"]
    assert body["environment"] == "dev"


def test_home_reports_whether_the_secret_is_loaded_but_never_its_value(client):
    assert client.get("/").json()["secret_loaded"] is False

    settings = load_settings({"APP_SECRET_KEY": "test-only-value"})
    response = TestClient(create_app(settings)).get("/")
    assert response.json()["secret_loaded"] is True
    assert "test-only-value" not in response.text


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_version_returns_build_information(client):
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json() == {
        "version": "1.2.3",
        "git_sha": "abc123",
        "build_time": "2026-12-17T00:00:00Z",
    }


def test_unknown_path_returns_404(client):
    assert client.get("/does-not-exist").status_code == 404


def test_requests_are_logged(client, caplog):
    with caplog.at_level(logging.INFO, logger="app"):
        client.get("/")
    records = [r for r in caplog.records if r.getMessage() == "request completed"]
    assert len(records) == 1
    assert records[0].path == "/"
    assert records[0].status == 200


def test_health_checks_are_not_logged_at_info(client, caplog):
    with caplog.at_level(logging.INFO, logger="app"):
        client.get("/health")
    assert not [r for r in caplog.records if r.getMessage() == "request completed"]


def test_json_formatter_outputs_one_json_object():
    record = logging.LogRecord("app", logging.INFO, __file__, 1, "hello", None, None)
    record.status = 200
    entry = json.loads(JsonFormatter().format(record))
    assert entry["message"] == "hello"
    assert entry["level"] == "INFO"
    assert entry["status"] == 200
