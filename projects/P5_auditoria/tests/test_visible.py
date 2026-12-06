"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def _adj(**kw):
    data = {"product_id": 1, "delta": -2, "user": "ana", "reason": "merma por rotura"}
    data.update(kw)
    return data


def test_crear_ajuste(client):
    r = client.post("/adjustments", json=_adj())
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 1
    assert body["user"] == "ana"
    assert body["created_at"]


def test_crear_con_fecha_historica(client):
    r = client.post("/adjustments", json=_adj(created_at="2026-01-10T09:30:00"))
    assert r.status_code == 201
    assert r.json()["created_at"].startswith("2026-01-10")


def test_listar_ajustes(client):
    client.post("/adjustments", json=_adj())
    client.post("/adjustments", json=_adj(user="luis"))
    assert len(client.get("/adjustments").json()) == 2


def test_campos_obligatorios_422(client):
    assert client.post("/adjustments", json={"product_id": 1}).status_code == 422
