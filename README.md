# Professional Data Pipeline

A Python-based data pipeline that fetches data from an external API, validates and cleans records, stores valid data in PostgreSQL, and exports valid and invalid records to CSV reports.

## Overview

This project demonstrates a structured data processing workflow with error handling, configurable settings, database integration, logging, and automated tests.

The pipeline currently uses the [JSONPlaceholder Posts API](https://jsonplaceholder.typicode.com/posts) as its data source.

## Features

- Fetch data from an external REST API
- HTTP error handling and request timeouts
- Data validation with detailed error reasons
- Data cleaning
- Separation of valid and invalid records
- Store valid records in PostgreSQL
- Export valid and invalid records to separate CSV files
- Configurable API URL and CSV output paths
- Logging
- Automated tests with pytest
- Database upsert support to avoid duplicate records

## Architecture

```text
External API
    |
    v
Data Ingestion
    |
    v
Validation
    |
    +----------------------+
    |                     |
    v                     v
Valid Records       Invalid Records
    |                     |
    v                     v
Cleaning             Error Reasons
    |
    +----------------------+
    |                     |
    v                     v
PostgreSQL          CSV Reports
                    (Valid & Invalid)
```

## Tech Stack

- Python
- Requests
- PostgreSQL
- Psycopg
- CSV
- Logging
- Pytest
- python-dotenv

## Project Structure

```text
data_pipeline/
├── src/
│   ├── config.py
│   ├── database.py
│   └── main.py
├── tests/
│   ├── test_api.py
│   ├── test_config.py
│   ├── test_csv.py
│   ├── test_database.py
│   ├── test_pipeline.py
│   └── test_validation.py
├── data/
├── logs/
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10+
- PostgreSQL
- pip

## Installation

Clone the repository:

```bash
git clone https://github.com/Mitra-90/professional-data-pipeline.git
cd professional-data-pipeline
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the main dependencies:

```bash
pip install -r requirements.txt
```

For development and testing, install the development dependencies:

```bash
pip install -r requirements-dev.txt
```


## Database Setup

Create a PostgreSQL database and user for the project, then configure the connection details in your `.env` file.

The pipeline expects a `posts` table with the following columns:

| Column | Type | Description |
|---|---|---|
| id | INTEGER (Primary Key) | Post ID |
| user_id | INTEGER | User ID |
| title | TEXT | Post title |
| body | TEXT | Post content |
| created_at | TIMESTAMPTZ | Record creation timestamp |

Example table creation SQL:

```sql
CREATE TABLE posts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    title TEXT,
    body TEXT,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
```

## Configuration

Create a `.env` file in the project root using `.env.example` as a template.

Configuration variables:

| Variable | Description |
|---|---|
| `API_URL` | Source API endpoint |
| `VALID_CSV_PATH` | Output path for valid records |
| `INVALID_CSV_PATH` | Output path for invalid records |
| `DB_HOST` | PostgreSQL host |
| `DB_PORT` | PostgreSQL port |
| `DB_NAME` | Database name |
| `DB_USER` | Database username |
| `DB_PASSWORD` | Database password |

Do not commit your `.env` file or credentials to GitHub.

## Run the Pipeline

Run the pipeline from the project root:

```bash
python -m src.main
```

The pipeline fetches data, validates and cleans records, exports CSV reports, and stores valid records in PostgreSQL.

## Output

The pipeline generates:

- `data/valid_posts.csv` — valid, cleaned records
- `data/invalid_posts.csv` — invalid records and validation error reasons
- `logs/pipeline.log` — execution logs

Generated files are excluded from Git tracking.

## Testing

Run the complete test suite using pytest:

```bash
pytest -v
```

## Code Quality

This project uses Ruff for linting and code quality checks.

Run Ruff to check the code:

```bash
ruff check .
```

To automatically fix supported issues:

```bash
ruff check . --fix
```
Tests cover validation, API behavior, CSV export, database operations, configuration, and pipeline execution.

## Current Status

- API ingestion implemented
- Validation and cleaning implemented
- Valid/invalid record separation implemented
- PostgreSQL integration implemented
- CSV report generation implemented
- Configuration via environment variables implemented
- Automated test suite implemented

## Future Improvements

- Support additional data sources and schemas
- Implement retry logic for transient API failures
- Add scheduled pipeline execution
- Improve monitoring and observability
- Integrate AI-powered data analysis

## Author

**Mitra Monfared**

GitHub: [Mitra-90](https://github.com/Mitra-90)
