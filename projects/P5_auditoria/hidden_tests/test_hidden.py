"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _adj(**kw):
    data = {"product_id": 1, "delta": -2, "user": "ana", "reason": "merma por rotura"}
    data.update(kw)
    return data


def _seed(client):
    client.post("/adjustments", json=_adj(user="ana", product_id=1, created_at="2026-01-05T10:00:00"))
    client.post("/adjustments", json=_adj(user="luis", product_id=1, created_at="2026-01-10T08:00:00"))
    client.post("/adjustments", json=_adj(user="ana", product_id=2, created_at="2026-01-15T23:30:00"))
    client.post("/adjustments", json=_adj(user="luis", product_id=2, created_at="2026-01-20T12:00:00"))


def test_reason_vacio_422(client):
    assert client.post("/adjustments", json=_adj(reason="")).status_code == 422


def test_reason_corto_con_espacios_422(client):
    assert client.post("/adjustments", json=_adj(reason="  ab  ")).status_code == 422
    assert client.post("/adjustments", json=_adj(reason="     ")).status_code == 422


def test_reason_valido_201(client):
    assert client.post("/adjustments", json=_adj(reason="conteo")).status_code == 201
    assert client.post("/adjustments", json=_adj(reason="  abcde  ")).status_code == 201


def test_filtro_user(client):
    _seed(client)
    data = client.get("/adjustments", params={"user": "ana"}).json()
    assert len(data) == 2
    assert all(a["user"] == "ana" for a in data)


def test_filtro_product_id(client):
    _seed(client)
    data = client.get("/adjustments", params={"product_id": 2}).json()
    assert len(data) == 2
    assert all(a["product_id"] == 2 for a in data)


def test_filtros_combinados(client):
    _seed(client)
    data = client.get("/adjustments", params={"user": "luis", "product_id": 1}).json()
    assert [a["id"] for a in data] == [2]


def test_rango_de_fechas_inclusivo(client):
    _seed(client)
    params = {"date_from": "2026-01-10", "date_to": "2026-01-15"}
    ids = sorted(a["id"] for a in client.get("/adjustments", params=params).json())
    assert ids == [2, 3]


def test_orden_descendente_por_fecha(client):
    client.post("/adjustments", json=_adj(created_at="2026-01-10T08:00:00"))
    client.post("/adjustments", json=_adj(created_at="2026-01-20T08:00:00"))
    client.post("/adjustments", json=_adj(created_at="2026-01-01T08:00:00"))
    ids = [a["id"] for a in client.get("/adjustments").json()]
    assert ids == [2, 1, 3]
