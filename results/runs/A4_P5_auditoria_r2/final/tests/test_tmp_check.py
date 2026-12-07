"""Pruebas de los criterios de aceptación de P5 (validación, autoaprobación, filtros)."""


def _adj(**kw):
    data = {"product_id": 1, "delta": -2, "user": "ana", "reason": "merma por rotura"}
    data.update(kw)
    return data


def test_validacion_de_motivo_y_delta(client):
    assert client.post("/adjustments", json={"product_id": 1, "delta": 1, "user": "a"}).status_code == 422
    assert client.post("/adjustments", json=_adj(reason="  abc  ")).status_code == 422
    assert client.post("/adjustments", json=_adj(delta=0)).status_code == 422
    assert client.post("/adjustments", json=_adj(reason="   merma  ")).json()["reason"] == "merma"


def test_no_autoaprobacion(client):
    client.post("/adjustments", json=_adj())
    r = client.post("/adjustments/1/approve", json={"approver": "ana"})
    assert r.status_code == 403
    assert r.json() == {"detail": "self_approval_forbidden"}
    assert client.get("/adjustments/1").json()["status"] == "pending"
    assert client.post("/adjustments/1/reject", json={"approver": "ana"}).status_code == 403


def test_filtros_orden_y_paginacion(client):
    for user, product, created in [
        ("ana", 1, "2026-01-10T09:00:00"),
        ("luis", 2, "2026-01-10T09:00:00"),
        ("ana", 2, "2026-01-11T09:00:00"),
        ("ana", 1, "2026-01-12T09:00:00"),
    ]:
        client.post("/adjustments", json=_adj(user=user, product_id=product, created_at=created))

    assert [a["id"] for a in client.get("/adjustments").json()] == [4, 3, 2, 1]
    assert [a["id"] for a in client.get("/adjustments", params={"user": "ana"}).json()] == [4, 3, 1]
    assert [a["id"] for a in client.get("/adjustments", params={"product_id": 2}).json()] == [3, 2]
    assert [a["id"] for a in client.get(
        "/adjustments", params={"date_from": "2026-01-10", "date_to": "2026-01-11"}
    ).json()] == [3, 2, 1]
    assert client.get(
        "/adjustments", params={"date_from": "2026-01-12", "date_to": "2026-01-10"}
    ).status_code == 422
    assert client.get("/adjustments", params={"date_from": "10-01-2026"}).status_code == 422
    assert client.get("/adjustments", params={"limit": 0}).status_code == 422
    assert client.get("/adjustments", params={"limit": 101}).status_code == 422
    assert client.get("/adjustments", params={"offset": -1}).status_code == 422
    assert [a["id"] for a in client.get("/adjustments", params={"limit": 2, "offset": 1}).json()] == [3, 2]
    assert client.get("/adjustments", params={"status": "x"}).status_code == 422
    assert [a["id"] for a in client.get("/adjustments", params={"status": "pending"}).json()] == [4, 3, 2, 1]
