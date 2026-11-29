import importlib

from src import config


def test_config_reads_custom_environment_variables(monkeypatch):
    monkeypatch.setenv("API_URL", "https://example.com/api")
    monkeypatch.setenv("VALID_CSV_PATH", "custom/valid.csv")
    monkeypatch.setenv("INVALID_CSV_PATH", "custom/invalid.csv")

    importlib.reload(config)

    assert config.API_URL == "https://example.com/api"
    assert config.VALID_CSV_PATH == "custom/valid.csv"
    assert config.INVALID_CSV_PATH == "custom/invalid.csv"


def test_config_uses_default_values(monkeypatch, tmp_path):
    monkeypatch.delenv("API_URL", raising=False)
    monkeypatch.delenv("VALID_CSV_PATH", raising=False)
    monkeypatch.delenv("INVALID_CSV_PATH", raising=False)

    # Prevent loading the project's real .env file
    monkeypatch.chdir(tmp_path)

    importlib.reload(config)

    assert config.API_URL == "https://jsonplaceholder.typicode.com/posts"
    assert config.VALID_CSV_PATH == "data/valid_posts.csv"
    assert config.INVALID_CSV_PATH == "data/invalid_posts.csv"
