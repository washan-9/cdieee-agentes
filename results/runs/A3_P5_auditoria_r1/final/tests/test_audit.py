"""Pruebas de los criterios de aceptación de la auditoría de ajustes."""


def _adj(**kw):
    data = {"product_id": 1, "delta": -2, "user": "ana", "reason": "merma por rotura"}
    data.update(kw)
    return data


def test_reason_obligatorio_minimo_y_sin_espacios(client):
    assert client.post("/adjustments", json=_adj(reason="")).status_code == 422
    assert client.post("/adjustments", json=_adj(reason="    ")).status_code == 422
    assert client.post("/adjustments", json=_adj(reason="  ab  ")).status_code == 422
    r = client.post("/adjustments", json=_adj(reason="  abcde  "))
    assert r.status_code == 201
    assert r.json()["reason"] == "abcde"
    body = {"product_id": 1, "delta": 1, "user": "ana"}
    assert client.post("/adjustments", json=body).status_code == 422


def test_delta_no_puede_ser_cero(client):
    assert client.post("/adjustments", json=_adj(delta=0)).status_code == 422


def test_no_auto_aprobacion(client):
    client.post("/adjustments", json=_adj(user="ana"))
    r = client.post("/adjustments/1/approve", json={"approver": "ana"})
    assert r.status_code == 403
    assert r.json() == {"detail": "self_approval_forbidden"}
    assert client.get("/adjustments/1").json()["status"] == "pending"
    r = client.post("/adjustments/1/reject", json={"approver": "ana"})
    assert r.status_code == 403
    assert client.get("/adjustments/1").json()["status"] == "pending"
    assert client.post("/adjustments/1/approve", json={"approver": "jefe"}).status_code == 200


def test_filtros_orden_y_paginacion(client):
    client.post("/adjustments", json=_adj(user="ana", product_id=1, created_at="2026-01-10T09:00:00"))
    client.post("/adjustments", json=_adj(user="luis", product_id=2, created_at="2026-01-11T09:00:00"))
    client.post("/adjustments", json=_adj(user="ana", product_id=2, created_at="2026-01-11T09:00:00"))
    client.post("/adjustments", json=_adj(user="ana", product_id=1, created_at="2026-01-12T09:00:00"))
    client.post("/adjustments/2/approve", json={"approver": "jefe"})

    assert [a["id"] for a in client.get("/adjustments").json()] == [4, 3, 2, 1]
    assert [a["id"] for a in client.get("/adjustments", params={"user": "ana"}).json()] == [4, 3, 1]
    assert [a["id"] for a in client.get("/adjustments", params={"product_id": 2}).json()] == [3, 2]
    assert [a["id"] for a in client.get("/adjustments", params={"status": "approved"}).json()] == [2]
    assert [a["id"] for a in client.get("/adjustments", params={"date_from": "2026-01-11"}).json()] == [4, 3, 2]
    assert [a["id"] for a in client.get("/adjustments", params={"date_to": "2026-01-11"}).json()] == [3, 2, 1]
    assert [a["id"] for a in client.get(
        "/adjustments", params={"date_from": "2026-01-11", "date_to": "2026-01-11"}).json()] == [3, 2]
    assert [a["id"] for a in client.get(
        "/adjustments", params={"user": "ana", "product_id": 1, "date_from": "2026-01-11"}).json()] == [4]

    assert [a["id"] for a in client.get("/adjustments", params={"limit": 2}).json()] == [4, 3]
    assert [a["id"] for a in client.get("/adjustments", params={"limit": 2, "offset": 2}).json()] == [2, 1]


def test_parametros_invalidos_422(client):
    assert client.get("/adjustments", params={"limit": 0}).status_code == 422
    assert client.get("/adjustments", params={"limit": 101}).status_code == 422
    assert client.get("/adjustments", params={"offset": -1}).status_code == 422
    assert client.get(
        "/adjustments", params={"date_from": "2026-01-12", "date_to": "2026-01-11"}).status_code == 422
    assert client.get("/adjustments", params={"date_from": "2026-13-01"}).status_code == 422
    assert client.get("/adjustments", params={"status": "otro"}).status_code == 422
