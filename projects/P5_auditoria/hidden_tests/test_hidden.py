"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _adj(**kw):
    data = {"product_id": 1, "delta": -2, "user": "ana", "reason": "merma por rotura"}
    data.update(kw)
    return data


def _post(client, **kw):
    return client.post("/adjustments", json=_adj(**kw))


def _seed(client):
    _post(client, user="ana", product_id=1, created_at="2026-01-05T10:00:00")
    _post(client, user="luis", product_id=1, created_at="2026-01-10T08:00:00")
    _post(client, user="ana", product_id=2, created_at="2026-01-15T23:30:00")
    _post(client, user="luis", product_id=2, created_at="2026-01-20T12:00:00")


def _ids(client, **params):
    return [a["id"] for a in client.get("/adjustments", params=params).json()]


def test_reason_invalido_422(client):
    assert _post(client, reason="").status_code == 422
    assert _post(client, reason="  ab  ").status_code == 422
    assert _post(client, reason="      ").status_code == 422
    assert client.get("/adjustments").json() == []


def test_reason_valido_se_guarda_recortado(client):
    r = _post(client, reason="  conteo  ")
    assert r.status_code == 201
    assert r.json()["reason"] == "conteo"


def test_delta_cero_422(client):
    assert _post(client, delta=0).status_code == 422


def test_no_autoaprobacion_403(client):
    _post(client, user="ana")
    r = client.post("/adjustments/1/approve", json={"approver": "ana"})
    assert r.status_code == 403
    assert r.json() == {"detail": "self_approval_forbidden"}
    assert client.post("/adjustments/1/reject", json={"approver": "ana"}).status_code == 403
    assert client.get("/adjustments/1").json()["status"] == "pending"


def test_filtros_user_product_status(client):
    _seed(client)
    client.post("/adjustments/1/approve", json={"approver": "jefe"})
    assert sorted(_ids(client, user="ana")) == [1, 3]
    assert sorted(_ids(client, product_id=2)) == [3, 4]
    assert _ids(client, status="approved") == [1]
    assert _ids(client, user="luis", product_id=1) == [2]


def test_rango_de_fechas_inclusivo(client):
    _seed(client)
    assert sorted(_ids(client, date_from="2026-01-10", date_to="2026-01-15")) == [2, 3]
    assert sorted(_ids(client, date_from="2026-01-15")) == [3, 4]


def test_rango_de_fechas_invertido_422(client):
    _seed(client)
    r = client.get("/adjustments", params={"date_from": "2026-01-20", "date_to": "2026-01-10"})
    assert r.status_code == 422


def test_orden_descendente_por_fecha_y_desempate(client):
    _post(client, created_at="2026-01-10T08:00:00")
    _post(client, created_at="2026-01-20T08:00:00")
    _post(client, created_at="2026-01-01T08:00:00")
    _post(client, created_at="2026-01-20T08:00:00")
    assert _ids(client) == [4, 2, 1, 3]


def test_paginacion_despues_de_ordenar(client):
    for day in (3, 9, 1, 7, 5):
        _post(client, created_at=f"2026-01-0{day}T10:00:00")
    assert _ids(client, limit=2) == [2, 4]
    assert _ids(client, limit=2, offset=2) == [5, 1]
    assert _ids(client, limit=2, offset=4) == [3]


def test_paginacion_limites_422(client):
    assert client.get("/adjustments", params={"limit": 0}).status_code == 422
    assert client.get("/adjustments", params={"limit": 101}).status_code == 422
    assert client.get("/adjustments", params={"offset": -1}).status_code == 422


def test_paginacion_combinada_con_filtros(client):
    _seed(client)
    assert _ids(client, user="luis", limit=1) == [4]


def test_regresion_resumen_y_revision(client):
    _post(client, delta=5, user="ana")
    _post(client, delta=-1, user="ana", product_id=2)
    client.post("/adjustments/1/approve", json={"approver": "jefe"})
    client.post("/adjustments/2/reject", json={"approver": "jefe"})
    assert client.get("/adjustments/summary").json() == [{"product_id": 1, "net_delta": 5, "approved_count": 1}]
    assert client.get("/adjustments/1").json()["reviewed_by"] == "jefe"
    assert client.post("/adjustments/1/approve", json={"approver": "jefe"}).status_code == 409
