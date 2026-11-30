import csv


def save_valid_posts(posts, filename):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["userId", "id", "title", "body"]
        )

        writer.writeheader()
        writer.writerows(posts)


def save_invalid_posts(records, filename):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["id", "title", "errors"]
        )

        writer.writeheader()

        for record in records:
            post = record["post"]

            if not isinstance(post, dict):
                post = {}

            writer.writerow({
                "id": post.get("id"),
                "title": post.get("title"),
                "errors": "; ".join(record["errors"])
            })
