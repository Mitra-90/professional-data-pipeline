import pytest
import psycopg


from unittest.mock import patch, MagicMock

from src.database import save_posts


def test_save_posts_with_empty_list():
    result = save_posts([])

    assert result == 0


def test_save_posts_with_valid_data():
    posts = [
        {
            "id": 1,
            "userId": 1,
            "title": "Test title",
            "body": "Test body"
        }
    ]

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.__enter__.return_value = mock_connection
    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor

    with patch("src.database.get_connection", return_value=mock_connection):
        result = save_posts(posts)

    assert result == 1

    mock_cursor.executemany.assert_called_once()

    saved_data = mock_cursor.executemany.call_args[0][1]

    assert saved_data == [
        (1, 1, "Test title", "Test body")
    ]
def test_save_posts_database_error():
    posts = [
        {
            "id": 1,
            "userId": 1,
            "title": "Test title",
            "body": "Test body"
        }
    ]

    with patch(
        "src.database.get_connection",
        side_effect=psycopg.OperationalError("Database connection failed")
    ):
        with pytest.raises(psycopg.OperationalError):
            save_posts(posts)
