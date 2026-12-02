import csv

from src.main import run_pipeline


def test_pipeline_successfully(tmp_path):
    fake_posts = [
        {
            "userId": 1,
            "id": 1,
            "title": "  Test title  ",
            "body": "  Test body  "
        },
        {
            "userId": 2,
            "id": 2,
            "title": "Invalid title",
            "body": 123
        }
    ]

    saved_posts = []

    def fake_fetch(url):
        return fake_posts

    def fake_save(posts):
        saved_posts.extend(posts)
        return len(posts)

    valid_csv = tmp_path / "valid.csv"
    invalid_csv = tmp_path / "invalid.csv"

    result = run_pipeline(
        url="https://example.com/posts",
        valid_csv=valid_csv,
        invalid_csv=invalid_csv,
        fetch_function=fake_fetch,
        save_function=fake_save
    )
    assert result == {
        "success": True,
        "csv_saved": True,
        "database_saved": True,
        "error": None
    }

    assert len(saved_posts) == 1

    assert saved_posts[0]["title"] == "Test title"
    assert saved_posts[0]["body"] == "Test body"

    with open(valid_csv, newline="", encoding="utf-8") as file:
        valid_rows = list(csv.DictReader(file))

    assert len(valid_rows) == 1

    with open(invalid_csv, newline="", encoding="utf-8") as file:
        invalid_rows = list(csv.DictReader(file))

    assert len(invalid_rows) == 1
    assert "Invalid body type" in invalid_rows[0]["errors"]

from unittest.mock import Mock

import requests


def test_pipeline_api_timeout(tmp_path):
    fake_save = Mock()

    def fake_fetch(url):
        raise requests.exceptions.Timeout("Request timed out")

    result = run_pipeline(
        url="https://example.com/posts",
        valid_csv=tmp_path / "valid.csv",
        invalid_csv=tmp_path / "invalid.csv",
        fetch_function=fake_fetch,
        save_function=fake_save
    )

    assert result == {
        "success": False,
        "csv_saved": False,
        "database_saved": False,
        "error": "api_timeout"
    }
    fake_save.assert_not_called()

def test_pipeline_database_error(tmp_path):
    import psycopg

    fake_posts = [
        {
            "userId": 1,
            "id": 1,
            "title": "Test title",
            "body": "Test body"
        }
    ]

    def fake_fetch(url):
        return fake_posts

    def fake_save(posts):
        raise psycopg.OperationalError("Database connection failed")

    result = run_pipeline(
        url="https://example.com/posts",
        valid_csv=tmp_path / "valid.csv",
        invalid_csv=tmp_path / "invalid.csv",
        fetch_function=fake_fetch,
        save_function=fake_save
    )
    assert result == {
        "success": False,
        "csv_saved": True,
        "database_saved": False,
        "error": "database_error"
    }
    assert (tmp_path / "valid.csv").exists()
    assert (tmp_path / "invalid.csv").exists()

def test_pipeline_http_error(tmp_path):
    import requests

    def fake_fetch(url):
        raise requests.exceptions.HTTPError("404 Not Found")

    result = run_pipeline(
        valid_csv=tmp_path / "valid.csv",
        invalid_csv=tmp_path / "invalid.csv",
        fetch_function=fake_fetch
    )

    assert result["success"] is False
    assert result["error"] == "http_error"


def test_pipeline_unexpected_error(tmp_path):
    def fake_fetch(url):
        raise ValueError("Unexpected problem")

    result = run_pipeline(
        valid_csv=tmp_path / "valid.csv",
        invalid_csv=tmp_path / "invalid.csv",
        fetch_function=fake_fetch
    )

    assert result["success"] is False
    assert result["error"] == "unexpected_error"


def test_pipeline_csv_error(tmp_path):
    fake_posts = [
        {
            "userId": 1,
            "id": 1,
            "title": "Test title",
            "body": "Test body"
        }
    ]

    def fake_fetch(url):
        return fake_posts

    def fake_csv_error(posts, path):
        raise OSError("CSV write failed")

    import src.main as main_module

    original_save_valid = main_module.save_valid_posts
    main_module.save_valid_posts = fake_csv_error

    try:
        result = run_pipeline(
            valid_csv=tmp_path / "valid.csv",
            invalid_csv=tmp_path / "invalid.csv",
            fetch_function=fake_fetch
        )
    finally:
        main_module.save_valid_posts = original_save_valid

    assert result["success"] is False
    assert result["csv_saved"] is False
    assert result["database_saved"] is False
    assert result["error"] == "csv_error"

def test_pipeline_csv_error_status(tmp_path):
    import src.main as main_module

    def fake_fetch(url):
        return []

    def fake_csv_error(posts, path):
        raise OSError("Permission denied")

    original_save_valid = main_module.save_valid_posts
    main_module.save_valid_posts = fake_csv_error

    try:
        result = run_pipeline(
            valid_csv=tmp_path / "valid.csv",
            invalid_csv=tmp_path / "invalid.csv",
            fetch_function=fake_fetch
        )
    finally:
        main_module.save_valid_posts = original_save_valid

    assert result["success"] is False
    assert result["csv_saved"] is False
    assert result["database_saved"] is False
    assert result["error"] == "csv_error"
