from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch) -> Iterator[TestClient]:
    monkeypatch.setenv("PM_DATABASE_PATH", str(tmp_path / "pm.sqlite"))

    with TestClient(app) as test_client:
        yield test_client
