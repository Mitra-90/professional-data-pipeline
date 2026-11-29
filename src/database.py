import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def save_posts(posts):
    if not posts:
        return 0

    query = """
        INSERT INTO posts (id, user_id, title, body)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (id)
        DO UPDATE SET
            user_id = EXCLUDED.user_id,
            title = EXCLUDED.title,
            body = EXCLUDED.body
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(
                query,
                [
                    (
                        post["id"],
                        post["userId"],
                        post["title"],
                        post["body"]
                    )
                    for post in posts
                ]
            )

    return len(posts)
