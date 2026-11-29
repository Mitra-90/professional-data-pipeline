import csv

from src.main import save_valid_posts


def test_save_valid_posts(tmp_path):
    posts = [
        {
            "userId": 1,
            "id": 1,
            "title": "Test title",
            "body": "Test body"
        }
    ]

    file_path = tmp_path / "posts.csv"

    save_valid_posts(posts, file_path)

    with open(file_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    assert reader.fieldnames == ["userId", "id", "title", "body"]

    assert len(rows) == 1

    assert rows[0]["id"] == "1"
    assert rows[0]["title"] == "Test title"
    assert rows[0]["body"] == "Test body"

def test_save_invalid_posts(tmp_path):
    from src.main import save_invalid_posts

    records = [
        {
            "post": {
                "id": 5,
                "title": "Invalid post"
            },
            "errors": ["Invalid userId type", "Missing body"]
        }
    ]

    file_path = tmp_path / "invalid_posts.csv"

    save_invalid_posts(records, file_path)

    with open(file_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    assert reader.fieldnames == ["id", "title", "errors"]

    assert len(rows) == 1

    assert rows[0]["id"] == "5"
    assert rows[0]["title"] == "Invalid post"

    assert rows[0]["errors"] == "Invalid userId type; Missing body"

def test_save_invalid_posts_with_non_dict_data(tmp_path):
    from src.main import save_invalid_posts

    records = [
        {
            "post": "invalid data",
            "errors": ["Record is not a dictionary"]
        }
    ]

    file_path = tmp_path / "invalid_posts.csv"

    save_invalid_posts(records, file_path)

    with open(file_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    assert len(rows) == 1
    assert rows[0]["id"] == ""
    assert rows[0]["title"] == ""
    assert rows[0]["errors"] == "Record is not a dictionary"

def test_save_valid_posts_with_empty_list(tmp_path):
    file_path = tmp_path / "empty_posts.csv"

    save_valid_posts([], file_path)

    with open(file_path, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    assert reader.fieldnames == ["userId", "id", "title", "body"]
    assert rows == []
