import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

DEFAULT_ORDER = {
    "client_name": "Test Client",
    "target_url": "https://example.com/page",
    "link_type": "guest_post",
    "price": 100,
}


@pytest.fixture()
def client():
    # Fresh in-memory SQLite database per test, isolated from orders.db.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=engine
    )

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # Deliberately not entered as a context manager: that would trigger the
    # app's startup event, which creates tables in the real orders.db.
    test_client = TestClient(app)
    yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def create_order(client):
    def _create_order(**overrides):
        payload = {**DEFAULT_ORDER, **overrides}
        response = client.post("/orders", json=payload)
        return response.json()

    return _create_order
