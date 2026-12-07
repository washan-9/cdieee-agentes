"""Pruebas de la auditoría de ajustes (motivo, delta, autoaprobación, filtros y paginación)."""


def _adj(**kw):
    data = {"product_id": 1, "delta": -2, "user": "ana", "reason": "merma por rotura"}
    data.update(kw)
    return data


def test_reason_obligatorio_y_sin_espacios(client):
    assert client.post("/adjustments", json=_adj(reason="   ")).status_code == 422
    assert client.post("/adjustments", json=_adj(reason="  abcd  ")).status_code == 422
    r = client.post("/adjustments", json=_adj(reason="  abcde  "))
    assert r.status_code == 201
    assert r.json()["reason"] == "abcde"


def test_delta_no_cero(client):
    assert client.post("/adjustments", json=_adj(delta=0)).status_code == 422


def test_no_autoaprobacion(client):
    client.post("/adjustments", json=_adj())
    r = client.post("/adjustments/1/approve", json={"approver": "ana"})
    assert r.status_code == 403
    assert r.json() == {"detail": "self_approval_forbidden"}
    assert client.get("/adjustments/1").json()["status"] == "pending"
    r = client.post("/adjustments/1/reject", json={"approver": "ana"})
    assert r.status_code == 403
    assert client.get("/adjustments/1").json()["status"] == "pending"


def test_filtros_orden_y_paginacion(client):
    client.post("/adjustments", json=_adj(created_at="2026-01-10T09:00:00", user="ana"))
    client.post("/adjustments", json=_adj(created_at="2026-01-10T09:00:00", user="luis"))
    client.post("/adjustments", json=_adj(created_at="2026-01-12T09:00:00", user="ana", product_id=2))
    client.post("/adjustments", json=_adj(created_at="2026-01-05T09:00:00", user="ana"))

    assert [a["id"] for a in client.get("/adjustments").json()] == [3, 2, 1, 4]
    assert [a["id"] for a in client.get("/adjustments", params={"user": "ana"}).json()] == [3, 1, 4]
    assert [a["id"] for a in client.get("/adjustments", params={"product_id": 2}).json()] == [3]
    assert [a["id"] for a in client.get(
        "/adjustments", params={"date_from": "2026-01-10", "date_to": "2026-01-10"}
    ).json()] == [2, 1]
    assert client.get(
        "/adjustments", params={"date_from": "2026-01-12", "date_to": "2026-01-10"}
    ).status_code == 422
    assert [a["id"] for a in client.get("/adjustments", params={"limit": 2, "offset": 1}).json()] == [2, 1]
    assert client.get("/adjustments", params={"limit": 0}).status_code == 422
    assert client.get("/adjustments", params={"limit": 101}).status_code == 422
    assert client.get("/adjustments", params={"offset": -1}).status_code == 422

    client.post("/adjustments/1/approve", json={"approver": "jefe"})
    assert [a["id"] for a in client.get("/adjustments", params={"status": "approved"}).json()] == [1]
