from src.validation import clean_post, validate_post


def test_valid_post():
    post = {
        "id": 1,
        "userId": 1,
        "title": "Test title",
        "body": "Test body"
    }

    errors = validate_post(post)

    assert errors == []


def test_invalid_post():
    post = {
        "id": "wrong",
        "userId": 1,
        "title": "Test title",
        "body": "Test body"
    }

    errors = validate_post(post)

    assert len(errors) > 0



def test_clean_post():
    post = {
        "id": 1,
        "userId": 1,
        "title": "  Test title  ",
        "body": "  Test body  "
    }

    cleaned_post = clean_post(post)

    assert cleaned_post["title"] == "Test title"
    assert cleaned_post["body"] == "Test body"

def test_non_dict_post():
    errors = validate_post("this is not a dictionary")

    assert len(errors) > 0

def test_missing_fields():
    post = {}

    errors = validate_post(post)

    assert len(errors) > 0

def test_invalid_title_type():
    post = {
        "id": 1,
        "userId": 1,
        "title": 123,
        "body": "Test body"
    }

    errors = validate_post(post)

    assert "Invalid title type" in errors

def test_invalid_user_id_type():
    post = {
        "id": 1,
        "userId": "wrong",
        "title": "Test title",
        "body": "Test body"
    }

    errors = validate_post(post)

    assert "Invalid userId type" in errors

def test_invalid_body_type():
    post = {
        "id": 1,
        "userId": 1,
        "title": "Test title",
        "body": 123
    }

    errors = validate_post(post)

    assert "Invalid body type" in errors

def test_multiple_validation_errors():
    post = {
        "id": "wrong",
        "userId": "wrong",
        "title": 123,
        "body": 456
    }

    errors = validate_post(post)

    assert "Invalid id type" in errors
    assert "Invalid userId type" in errors
    assert "Invalid title type" in errors
    assert "Invalid body type" in errors

def test_clean_post_does_not_modify_original():
    post = {
        "userId": 1,
        "id": 1,
        "title": "  Test title  ",
        "body": "  Test body  "
    }

    original_post = post.copy()

    cleaned_post = clean_post(post)

    assert cleaned_post["title"] == "Test title"
    assert cleaned_post["body"] == "Test body"

    assert post == original_post
    assert cleaned_post is not post
