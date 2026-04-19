"""
Sanity check: can Python connect to our MySQL database?

Run:
    python scripts/check_db_connection.py

Expected output:
    Connected! Result: 1
"""

import os
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlalchemy import create_engine, text


def main() -> None:
    # --- Step 1 ---------------------------------------------------------------
    # Load variables from the .env file into os.environ.
    # Hint: it's a one-liner — a function from dotenv with no arguments.
    # YOUR CODE HERE:

    # --- Step 2 ---------------------------------------------------------------
    # Read DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME from the environment.
    # Use os.environ["VAR_NAME"] so a missing var crashes loudly.
    # YOUR CODE HERE:
    # --- Step 3 ---------------------------------------------------------------
    # URL-encode the password so special chars (like "@") don't break the URL.
    # Hint: use quote_plus() from urllib.parse (already imported at the top).
    # YOUR CODE HERE:
    # --- Step 4 ---------------------------------------------------------------
    # Build the SQLAlchemy URL using an f-string.
    # Format: mysql+pymysql://USER:PASSWORD@HOST:PORT/DATABASE
    # YOUR CODE HERE:
    # --- Step 5 ---------------------------------------------------------------
    # Create the engine.
    # Hint: create_engine(url) — that's it.
    # YOUR CODE HERE:
    # --- Step 6 ---------------------------------------------------------------
    # Open a connection, run SELECT 1, print the result.
    # Hint: use a `with engine.connect() as conn:` block.
    # Inside: result = conn.execute(text("SELECT 1"))
    #         print("Connected! Result:", result.scalar())
    # YOUR CODE HERE:
    load_dotenv()
    db_host = os.environ["DB_HOST"]
    db_port = os.environ["DB_PORT"]
    db_user = os.environ["DB_USER"]
    db_pass = os.environ["DB_PASSWORD"]
    db_name = os.environ["DB_NAME"]
    safe_password = quote_plus(db_pass)
    url = f"mysql+pymysql://{db_user}:{safe_password}@{db_host}:{db_port}/{db_name}"
    engine = create_engine(url)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("Connected! Result:", result.scalar())


if __name__ == "__main__":
    main()
