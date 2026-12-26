"""Скрипт для заполнения данными таблиц в БД Postgres."""
import csv
import os

import psycopg2

from constants import DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER

DB_CONFIG = {
    "dbname": DB_NAME,
    "user": DB_USER,
    "password": DB_PASSWORD,
    "host": DB_HOST,
    "port": DB_PORT,
}

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "north_data")
TABLES = ("employees", "customers", "orders")
# порядок важен: orders ссылается на employees и customers


def load_csv(table: str) -> tuple[list[str], list[list]]:
    """Читает CSV, возвращает (заголовки, строки; пустые значения -> None)."""
    path = os.path.join(DATA_DIR, f"{table}_data.csv")
    with open(path, encoding="utf-8") as f:
        reader = csv.reader(f)
        columns = next(reader)
        rows = [[None if value == "" else value for value in row] for row in reader]
    return columns, rows


def main() -> None:
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            for table in TABLES:
                columns, rows = load_csv(table)
                cols = ", ".join(columns)
                placeholders = ", ".join(["%s"] * len(columns))
                cur.executemany(
                    f"INSERT INTO {table} ({cols}) VALUES ({placeholders})",
                    rows,
                )
                print(f"{table}: загружено строк — {len(rows)}")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
