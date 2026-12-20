import pytest

from app.config import load_settings


def test_defaults_when_no_variables_set():
    s = load_settings({})
    assert s.app_env == "local"
    assert s.log_level == "INFO"
    assert s.port == 8000
    assert s.app_version == "0.0.0-dev"


def test_reads_values_from_environment():
    s = load_settings(
        {"APP_ENV": "PROD", "LOG_LEVEL": "debug", "PORT": "9000", "GIT_SHA": "abc123"}
    )
    assert s.app_env == "prod"
    assert s.log_level == "DEBUG"
    assert s.port == 9000
    assert s.git_sha == "abc123"


@pytest.mark.parametrize(
    "env",
    [
        {"APP_ENV": "staging"},
        {"LOG_LEVEL": "loud"},
        {"PORT": "eighty"},
        {"PORT": "70000"},
    ],
)
def test_invalid_values_are_rejected(env):
    with pytest.raises(ValueError):
        load_settings(env)


def test_secret_key_is_read_but_hidden_when_settings_are_printed():
    value = "test-only-value"
    s = load_settings({"APP_SECRET_KEY": value})
    assert s.secret_key == value
    assert value not in repr(s)
