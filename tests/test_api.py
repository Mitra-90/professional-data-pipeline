from unittest.mock import patch, MagicMock

from src.main import fetch_posts

import pytest

def test_fetch_posts_successfully():
    fake_posts = [
        {
            "userId": 1,
            "id": 1,
            "title": "Test title",
            "body": "Test body"
        }
    ]

    mock_response = MagicMock()
    mock_response.json.return_value = fake_posts

    with patch(
        "src.main.requests.get",
        return_value=mock_response
    ) as mock_get:

        result = fetch_posts("https://example.com/posts")

    assert result == fake_posts

    mock_get.assert_called_once_with(
        "https://example.com/posts",
        timeout=10
    )

    mock_response.raise_for_status.assert_called_once()

def test_fetch_posts_http_error():
    import requests

    mock_response = MagicMock()

    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("404 Not Found")
    )

    with patch(
        "src.main.requests.get",
        return_value=mock_response
    ):
        with pytest.raises(requests.exceptions.HTTPError):
            fetch_posts("https://example.com/posts")

def test_fetch_posts_timeout():
    import requests

    with patch(
        "src.main.requests.get",
        side_effect=requests.exceptions.Timeout("Request timed out")
    ):
        with pytest.raises(requests.exceptions.Timeout):
            fetch_posts("https://example.com/posts")

