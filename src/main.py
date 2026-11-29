from src.config import API_URL, VALID_CSV_PATH, INVALID_CSV_PATH
import csv
import requests
import logging
import psycopg

from src.database import save_posts

def fetch_posts(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    return response.json()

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
    post["title"] = post["title"].strip()
    post["body"] = post["body"].strip()

    return post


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


def run_pipeline(
        url=API_URL,
        valid_csv=VALID_CSV_PATH,
        invalid_csv=INVALID_CSV_PATH,
        fetch_function=fetch_posts,
        save_function=save_posts
):
    logging.basicConfig(
        filename="logs/pipeline.log",
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        encoding="utf-8"
    )

    logging.info("Pipeline started")


    try:
        posts = fetch_function(url)

        logging.info(
            "Successfully fetched %s posts from API",
            len(posts)
        )

        valid_posts = []
        invalid_records = []

        for post in posts:
            errors = validate_post(post)

            if not errors:
                cleaned_post = clean_post(post)
                valid_posts.append(cleaned_post)

            else:
                invalid_records.append({
                    "post": post,
                    "errors": errors
                })

        print("Total Posts:", len(posts))
        print("Valid Posts:", len(valid_posts))
        print("Invalid Posts:", len(invalid_records))

        logging.info(
            "Validation completed: %s valid, %s invalid",
            len(valid_posts),
            len(invalid_records)
        )

        if invalid_records:
            logging.warning(
                "%s invalid records detected",
                len(invalid_records)
            )
         # Export CSV reports
        save_valid_posts(valid_posts, valid_csv)

        save_invalid_posts(invalid_records, invalid_csv)

        logging.info("CSV export completed successfully")

        print("CSV reports exported successfully!")


        # Save valid records to PostgreSQL
        saved_count = save_function(valid_posts)

        logging.info(
            "Successfully saved %s posts to PostgreSQL",
            saved_count
        )

        print("Posts saved to PostgreSQL:", saved_count)

       
        logging.info("Pipeline completed successfully")

    except requests.exceptions.Timeout:
        logging.exception("API request timed out")
        print("API request timed out")

    except requests.exceptions.HTTPError as e:
        logging.exception("HTTP error")
        print("HTTP error:", e)

    except requests.exceptions.RequestException as e:
        logging.exception("API request failed")
        print("Request error:", e)

    except psycopg.Error:
        logging.exception("Database operation failed")
        print("Database operation failed. Check pipeline.log")

    except Exception:
        logging.exception("Unexpected pipeline error")
        print("Unexpected error. Check pipeline.log")


def main():
    run_pipeline()


if __name__ == "__main__":
    main()
