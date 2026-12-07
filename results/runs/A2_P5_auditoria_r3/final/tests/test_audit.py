"""Pruebas de la auditoría de ajustes: validaciones, auto-revisión, filtros y paginación."""


def _adj(**kw):
    data = {"product_id": 1, "delta": -2, "user": "ana", "reason": "merma por rotura"}
    data.update(kw)
    return data


def test_reason_obligatorio_minimo_y_recortado(client):
    assert client.post("/adjustments", json=_adj(reason="     ")).status_code == 422
    assert client.post("/adjustments", json=_adj(reason="  abcd  ")).status_code == 422
    r = client.post("/adjustments", json=_adj(reason="  abcde  "))
    assert r.status_code == 201
    assert r.json()["reason"] == "abcde"


def test_delta_cero_422(client):
    assert client.post("/adjustments", json=_adj(delta=0)).status_code == 422


def test_no_auto_aprobacion(client):
    client.post("/adjustments", json=_adj())
    for action in ("approve", "reject"):
        r = client.post(f"/adjustments/1/{action}", json={"approver": "ana"})
        assert r.status_code == 403
        assert r.json() == {"detail": "self_approval_forbidden"}
    assert client.get("/adjustments/1").json()["status"] == "pending"
    assert client.post("/adjustments/1/approve", json={"approver": "jefe"}).status_code == 200


def test_filtros_orden_y_paginacion(client):
    client.post("/adjustments", json=_adj(created_at="2026-01-10T09:00:00", user="ana"))
    client.post("/adjustments", json=_adj(created_at="2026-01-10T09:00:00", user="luis"))
    client.post("/adjustments", json=_adj(created_at="2026-01-12T09:00:00", user="ana", product_id=2))
    client.post("/adjustments", json=_adj(created_at="2026-01-05T09:00:00", user="ana"))

    assert [a["id"] for a in client.get("/adjustments").json()] == [3, 2, 1, 4]
    assert [a["id"] for a in client.get("/adjustments", params={"user": "ana"}).json()] == [3, 1, 4]
    assert [a["id"] for a in client.get("/adjustments", params={"product_id": 2}).json()] == [3]
    assert [a["id"] for a in client.get(
        "/adjustments", params={"date_from": "2026-01-10", "date_to": "2026-01-10"}).json()] == [2, 1]
    assert [a["id"] for a in client.get(
        "/adjustments", params={"date_from": "2026-01-11"}).json()] == [3]
    assert [a["id"] for a in client.get(
        "/adjustments", params={"limit": 2, "offset": 1}).json()] == [2, 1]


def test_parametros_invalidos_422(client):
    assert client.get("/adjustments", params={"date_from": "2026-01-12", "date_to": "2026-01-10"}).status_code == 422
    assert client.get("/adjustments", params={"date_from": "10-01-2026"}).status_code == 422
    assert client.get("/adjustments", params={"limit": 0}).status_code == 422
    assert client.get("/adjustments", params={"limit": 101}).status_code == 422
    assert client.get("/adjustments", params={"offset": -1}).status_code == 422
    assert client.get("/adjustments", params={"status": "nope"}).status_code == 422


def test_filtro_por_status(client):
    client.post("/adjustments", json=_adj())
    client.post("/adjustments", json=_adj())
    client.post("/adjustments/1/approve", json={"approver": "jefe"})
    assert [a["id"] for a in client.get("/adjustments", params={"status": "approved"}).json()] == [1]
    assert [a["id"] for a in client.get("/adjustments", params={"status": "pending"}).json()] == [2]


def test_limite_por_defecto_50(client):
    for _ in range(60):
        client.post("/adjustments", json=_adj())
    assert len(client.get("/adjustments").json()) == 50
    assert len(client.get("/adjustments", params={"limit": 100}).json()) == 60


def test_orden_y_filtro_con_zona_horaria(client):
    client.post("/adjustments", json=_adj(created_at="2026-01-10T09:00:00+02:00"))
    client.post("/adjustments", json=_adj(created_at="2026-01-10T08:00:00+00:00"))
    assert [a["id"] for a in client.get("/adjustments").json()] == [1, 2]
    assert [a["id"] for a in client.get(
        "/adjustments", params={"date_from": "2026-01-10", "date_to": "2026-01-10"}).json()] == [1, 2]
