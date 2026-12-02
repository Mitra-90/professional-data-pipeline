import os

from dotenv import load_dotenv

load_dotenv()


API_URL = os.getenv(
    "API_URL",
    "https://jsonplaceholder.typicode.com/posts"
)

VALID_CSV_PATH = os.getenv(
    "VALID_CSV_PATH",
    "data/valid_posts.csv"
)

INVALID_CSV_PATH = os.getenv(
    "INVALID_CSV_PATH",
    "data/invalid_posts.csv"
)
