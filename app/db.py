import os
import psycopg2
from tenacity import retry, stop_after_attempt, wait_fixed

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}

@retry(stop=stop_after_attempt(5), wait=wait_fixed(3))
def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def create_table(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                name_character_count INTEGER NOT NULL
            );
        """)
        conn.commit()

def insert_users(conn, users):
    with conn.cursor() as cur:
        for u in users:
            cur.execute("""
                INSERT INTO users (id, name, email, name_character_count)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING;
            """, (
                u["id"], u["name"], u["email"], u["name_character_count"]
            ))
        conn.commit()