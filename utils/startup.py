import psycopg2
from config import DATABASE_URL

_DDL = """
CREATE TABLE IF NOT EXISTS cleaning_jobs (
    id            SERIAL PRIMARY KEY,
    job_id        VARCHAR(36) UNIQUE NOT NULL DEFAULT gen_random_uuid()::text,
    data_type     VARCHAR(20) NOT NULL,
    input_count   INTEGER NOT NULL,
    output_count  INTEGER NOT NULL,
    issues_found  INTEGER DEFAULT 0,
    input_tokens  INTEGER DEFAULT 0,
    output_tokens INTEGER DEFAULT 0,
    created_at    TIMESTAMPTZ DEFAULT NOW()
);
"""


def check_and_init():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not set.")
    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute(_DDL)
        conn.commit()
        print("[startup] agent-data-cleaning DB initialized.")
    finally:
        conn.close()


def log_job(data_type: str, input_count: int, output_count: int,
            issues_found: int, usage: dict):
    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO cleaning_jobs "
                "(data_type, input_count, output_count, issues_found, input_tokens, output_tokens) "
                "VALUES (%s,%s,%s,%s,%s,%s)",
                (data_type, input_count, output_count, issues_found,
                 usage.get("input_tokens", 0), usage.get("output_tokens", 0)),
            )
        conn.commit()
    finally:
        conn.close()
