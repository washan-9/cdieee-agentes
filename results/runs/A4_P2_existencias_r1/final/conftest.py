"""Fixture común: cliente de pruebas con el estado en memoria reiniciado."""
import pytest
from fastapi.testclient import TestClient

from app.main import app, reset_state


@pytest.fixture
def client():
    reset_state()
    with TestClient(app) as c:
        yield c
    reset_state()
