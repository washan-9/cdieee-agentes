"""Pruebas del endpoint GET /stock/low (existencias bajas por almacén)."""


def _wh(client, code, active=True):
    assert client.post("/warehouses", json={"code": code, "name": code.upper(), "active": active}).status_code == 201


def test_low_stock_almacenes_activos_por_defecto(client):
    _wh(client, "lima")
    _wh(client, "cusco")
    _wh(client, "viejo", active=False)
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/1/cusco", json={"quantity": 3})
    client.put("/stock/2/lima", json={"quantity": 0})
    client.put("/stock/3/viejo", json={"quantity": 1})
    client.put("/stock/4/lima", json={"quantity": 20})
    assert client.get("/stock/low").json() == [
        {"product_id": 2, "total": 0, "missing": 10},
        {"product_id": 1, "total": 8, "missing": 2},
    ]


def test_low_stock_include_inactive(client):
    _wh(client, "lima")
    _wh(client, "viejo", active=False)
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/3/viejo", json={"quantity": 1})
    assert client.get("/stock/low", params={"include_inactive": True}).json() == [
        {"product_id": 3, "total": 1, "missing": 9},
        {"product_id": 1, "total": 5, "missing": 5},
    ]


def test_low_stock_filtra_por_almacen_inactivo(client):
    _wh(client, "lima")
    _wh(client, "viejo", active=False)
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/3/viejo", json={"quantity": 1})
    assert client.get("/stock/low", params={"warehouse": "viejo"}).json() == [
        {"product_id": 3, "total": 1, "missing": 9},
    ]


def test_low_stock_threshold_y_errores(client):
    _wh(client, "lima")
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/2/lima", json={"quantity": 0})
    assert client.get("/stock/low", params={"warehouse": "lima", "threshold": 6}).json() == [
        {"product_id": 2, "total": 0, "missing": 6},
        {"product_id": 1, "total": 5, "missing": 1},
    ]
    assert client.get("/stock/low", params={"threshold": -1}).status_code == 422
    assert client.get("/stock/low", params={"warehouse": "nope"}).status_code == 404
