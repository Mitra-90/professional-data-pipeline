import logging

import psycopg
import requests

from src.config import API_URL, VALID_CSV_PATH, INVALID_CSV_PATH
from src.database import save_posts
from src.api import fetch_posts
from src.validation import validate_post, clean_post
from src.csv_handler import save_valid_posts, save_invalid_posts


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

        save_valid_posts(valid_posts, valid_csv)
        save_invalid_posts(invalid_records, invalid_csv)

        logging.info("CSV export completed successfully")
        print("CSV reports exported successfully!")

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

    except requests.exceptions.HTTPError as error:
        logging.exception("HTTP error")
        print("HTTP error:", error)

    except requests.exceptions.RequestException as error:
        logging.exception("API request failed")
        print("Request error:", error)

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
