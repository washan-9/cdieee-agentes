"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def _adj(**kw):
    data = {"product_id": 1, "delta": -2, "user": "ana", "reason": "merma por rotura"}
    data.update(kw)
    return data


def test_crear_ajuste_pendiente(client):
    r = client.post("/adjustments", json=_adj())
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 1
    assert body["status"] == "pending"
    assert body["created_at"]


def test_crear_con_fecha_historica(client):
    r = client.post("/adjustments", json=_adj(created_at="2026-01-10T09:30:00"))
    assert r.json()["created_at"].startswith("2026-01-10")


def test_aprobar_y_resumen(client):
    client.post("/adjustments", json=_adj(delta=5))
    client.post("/adjustments", json=_adj(delta=-2))
    client.post("/adjustments", json=_adj(delta=100))
    assert client.post("/adjustments/1/approve", json={"approver": "jefe"}).json()["status"] == "approved"
    client.post("/adjustments/2/approve", json={"approver": "jefe"})
    client.post("/adjustments/3/reject", json={"approver": "jefe"})
    assert client.get("/adjustments/summary").json() == [{"product_id": 1, "net_delta": 3, "approved_count": 2}]


def test_revision_doble_409(client):
    client.post("/adjustments", json=_adj())
    client.post("/adjustments/1/reject", json={"approver": "jefe"})
    assert client.post("/adjustments/1/approve", json={"approver": "jefe"}).status_code == 409


def test_listar_y_404(client):
    client.post("/adjustments", json=_adj())
    client.post("/adjustments", json=_adj(user="luis"))
    assert len(client.get("/adjustments").json()) == 2
    assert client.get("/adjustments/99").status_code == 404
