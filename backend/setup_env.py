"""Interactive setup: writes backend/.env and creates the MySQL database.

Run:  python setup_env.py
Press Enter at the password prompt to use a local SQLite file instead of MySQL.
"""
import getpass
import secrets
from pathlib import Path
from urllib.parse import quote_plus

import pymysql

ENV_FILE = Path(__file__).resolve().parent / ".env"
DB_NAME = "get_my_home"


def mysql_url() -> str | None:
    """Ask for MySQL details, create the database and return its URL (None = use SQLite)."""
    password = getpass.getpass("MySQL password (leave empty to use SQLite instead): ")
    if not password:
        return None
    user = input("MySQL user [root]: ").strip() or "root"
    host = input("MySQL host [localhost]: ").strip() or "localhost"
    port = int(input("MySQL port [3306]: ").strip() or 3306)

    connection = pymysql.connect(host=host, port=port, user=user, password=password)
    with connection, connection.cursor() as cursor:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4")
    print(f"Database '{DB_NAME}' is ready.")
    return f"mysql+pymysql://{quote_plus(user)}:{quote_plus(password)}@{host}:{port}/{DB_NAME}?charset=utf8mb4"


def main() -> None:
    if ENV_FILE.exists() and input(".env already exists. Overwrite? [y/N]: ").strip().lower() != "y":
        return
    url = mysql_url() or "sqlite:///./get_my_home.db"
    ENV_FILE.write_text(
        f"DATABASE_URL={url}\n"
        f"SECRET_KEY={secrets.token_hex(32)}\n"
        "ALGORITHM=HS256\n"
        "ACCESS_TOKEN_EXPIRE_MINUTES=1440\n"
        "CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173\n",
        encoding="utf-8",
    )
    print(f"Wrote {ENV_FILE}\nNext: python seed.py")


if __name__ == "__main__":
    main()
