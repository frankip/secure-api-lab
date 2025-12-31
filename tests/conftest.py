from fastapi.testclient import TestClient
import subprocess
import time
import pytest

from app.main import app
from app.db import SessionLocal


@pytest.fixture(scope="session", autouse=True)
def seed_db():
    # Run the seed script once per test session to populate the DB.
    subprocess.run(["python", "scripts/seeds.py"], check=True)
    # small pause to ensure DB is ready
    time.sleep(0.1)
    yield


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
