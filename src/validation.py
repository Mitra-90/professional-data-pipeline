def validate_post(post):
    errors = []

    if not isinstance(post, dict):
        return ["Record is not a dictionary"]

    if "id" not in post:
        errors.append("Missing id")
    elif type(post["id"]) is not int:
        errors.append("Invalid id type")

    if "userId" not in post:
        errors.append("Missing userId")
    elif type(post["userId"]) is not int:
        errors.append("Invalid userId type")

    if "title" not in post:
        errors.append("Missing title")
    elif not isinstance(post["title"], str):
        errors.append("Invalid title type")

    if "body" not in post:
        errors.append("Missing body")
    elif not isinstance(post["body"], str):
        errors.append("Invalid body type")

    return errors


def clean_post(post):
    cleaned_post = post.copy()

    cleaned_post["title"] = post["title"].strip()
    cleaned_post["body"] = post["body"].strip()

    return cleaned_post
