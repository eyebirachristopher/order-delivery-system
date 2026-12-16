import os

import pytest
from dotenv import load_dotenv

from app.db import get_conn, init_db

load_dotenv()


@pytest.fixture(autouse=True)
def clean_db(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_DATABASE_URL"])
    monkeypatch.delenv("WEBHOOK_URL", raising=False)
    init_db()
    with get_conn() as conn:
        conn.execute("TRUNCATE orders, users RESTART IDENTITY")