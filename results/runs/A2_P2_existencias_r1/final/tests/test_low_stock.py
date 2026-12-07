"""Pruebas del endpoint GET /stock/low (existencias bajas por almacén)."""


def _wh(client, code, active=True):
    assert client.post("/warehouses", json={"code": code, "name": code.upper(), "active": active}).status_code == 201


def test_low_por_defecto_suma_almacenes_activos(client):
    _wh(client, "lima")
    _wh(client, "cusco")
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/1/cusco", json={"quantity": 3})
    client.put("/stock/2/lima", json={"quantity": 0})
    client.put("/stock/3/lima", json={"quantity": 10})
    r = client.get("/stock/low")
    assert r.status_code == 200
    assert r.json() == [
        {"product_id": 2, "total": 0, "missing": 10},
        {"product_id": 1, "total": 8, "missing": 2},
    ]


def test_low_ignora_almacenes_inactivos_salvo_include_inactive(client):
    _wh(client, "lima")
    _wh(client, "cusco", active=False)
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/1/cusco", json={"quantity": 1})
    client.put("/stock/2/cusco", json={"quantity": 2})
    assert client.get("/stock/low").json() == [{"product_id": 1, "total": 5, "missing": 5}]
    assert client.get("/stock/low", params={"include_inactive": "true"}).json() == [
        {"product_id": 2, "total": 2, "missing": 8},
        {"product_id": 1, "total": 6, "missing": 4},
    ]


def test_low_filtra_por_almacen_aunque_este_inactivo(client):
    _wh(client, "lima")
    _wh(client, "cusco", active=False)
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/1/cusco", json={"quantity": 1})
    client.put("/stock/2/cusco", json={"quantity": 2})
    assert client.get("/stock/low", params={"warehouse": "cusco"}).json() == [
        {"product_id": 1, "total": 1, "missing": 9},
        {"product_id": 2, "total": 2, "missing": 8},
    ]


def test_low_errores(client):
    _wh(client, "lima")
    assert client.get("/stock/low", params={"threshold": -1}).status_code == 422
    assert client.get("/stock/low", params={"threshold": "x"}).status_code == 422
    assert client.get("/stock/low", params={"warehouse": "nope"}).status_code == 404
    assert client.get("/stock/low", params={"threshold": 0}).json() == []
