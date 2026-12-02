import csv
import logging

import psycopg
import requests

from src.api import fetch_posts
from src.config import API_URL, INVALID_CSV_PATH, VALID_CSV_PATH
from src.csv_handler import save_invalid_posts, save_valid_posts
from src.database import save_posts
from src.validation import clean_post, validate_post

logger = logging.getLogger(__name__)


def run_pipeline(
    url=API_URL,
    valid_csv=VALID_CSV_PATH,
    invalid_csv=INVALID_CSV_PATH,
    fetch_function=fetch_posts,
    save_function=save_posts
):
    result = {
        "success": False,
        "csv_saved": False,
        "database_saved": False,
        "error": None
    }

    logger.info("Pipeline started")

    try:
        posts = fetch_function(url)

        logger.info(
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

        logger.info(
            "Validation completed: %s valid, %s invalid",
            len(valid_posts),
            len(invalid_records)
        )

        if invalid_records:
            logger.warning(
                "%s invalid records detected",
                len(invalid_records)
            )

        save_valid_posts(valid_posts, valid_csv)
        save_invalid_posts(invalid_records, invalid_csv)

        result["csv_saved"] = True

        logger.info("CSV export completed successfully")
        print("CSV reports exported successfully!")

        saved_count = save_function(valid_posts)

        result["database_saved"] = True

        logger.info(
            "Successfully saved %s posts to PostgreSQL",
            saved_count
        )

        print("Posts saved to PostgreSQL:", saved_count)

        result["success"] = True

        logger.info("Pipeline completed successfully")

        return result

    except requests.exceptions.Timeout:
        logger.exception("API request timed out")
        print("API request timed out")
        result["error"] = "api_timeout"
        return result

    except requests.exceptions.HTTPError as error:
        logger.exception("HTTP error")
        print("HTTP error:", error)
        result["error"] = "http_error"
        return result

    except requests.exceptions.RequestException as error:
        logger.exception("API request failed")
        print("Request error:", error)
        result["error"] = "api_request_error"
        return result
    except (OSError, csv.Error):
        logger.exception("CSV file operation failed")
        print("CSV file operation failed. Check pipeline.log")
        result["error"] = "csv_error"
        return result
    except psycopg.Error:
        logger.exception("Database operation failed")
        print("Database operation failed. Check pipeline.log")
        result["error"] = "database_error"
        return result

    except Exception:
        logger.exception("Unexpected pipeline error")
        print("Unexpected error. Check pipeline.log")
        result["error"] = "unexpected_error"
        return result


def main():
    logging.basicConfig(
        filename="logs/pipeline.log",
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        encoding="utf-8"
    )

    run_pipeline()


if __name__ == "__main__":
    main()
