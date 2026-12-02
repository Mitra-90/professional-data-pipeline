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

    run_pipeline(
        url="https://example.com/posts",
        valid_csv=valid_csv,
        invalid_csv=invalid_csv,
        fetch_function=fake_fetch,
        save_function=fake_save
    )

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

    run_pipeline(
        url="https://example.com/posts",
        valid_csv=tmp_path / "valid.csv",
        invalid_csv=tmp_path / "invalid.csv",
        fetch_function=fake_fetch,
        save_function=fake_save
    )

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

    run_pipeline(
        url="https://example.com/posts",
        valid_csv=tmp_path / "valid.csv",
        invalid_csv=tmp_path / "invalid.csv",
        fetch_function=fake_fetch,
        save_function=fake_save
    )

    assert (tmp_path / "valid.csv").exists()
    assert (tmp_path / "invalid.csv").exists()
