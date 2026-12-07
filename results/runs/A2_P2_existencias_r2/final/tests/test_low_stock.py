"""Pruebas del endpoint GET /stock/low (existencias bajas por almacén)."""


def _wh(client, code, active=True):
    assert client.post("/warehouses", json={"code": code, "name": code.upper(), "active": active}).status_code == 201


def _stock(client, product_id, warehouse, quantity):
    assert client.put(f"/stock/{product_id}/{warehouse}", json={"quantity": quantity}).status_code == 200


def test_low_stock_por_defecto_solo_almacenes_activos(client):
    _wh(client, "lima")
    _wh(client, "cusco", active=False)
    _stock(client, 1, "lima", 5)
    _stock(client, 1, "cusco", 100)
    _stock(client, 2, "lima", 0)
    _stock(client, 3, "lima", 10)
    assert client.get("/stock/low").json() == [
        {"product_id": 2, "total": 0, "missing": 10},
        {"product_id": 1, "total": 5, "missing": 5},
    ]


def test_low_stock_include_inactive(client):
    _wh(client, "lima")
    _wh(client, "cusco", active=False)
    _stock(client, 1, "lima", 5)
    _stock(client, 1, "cusco", 100)
    _stock(client, 2, "lima", 0)
    assert client.get("/stock/low", params={"include_inactive": True}).json() == [
        {"product_id": 2, "total": 0, "missing": 10}
    ]


def test_low_stock_producto_solo_en_almacen_inactivo(client):
    _wh(client, "lima")
    _wh(client, "cusco", active=False)
    _stock(client, 7, "cusco", 1)
    assert client.get("/stock/low").json() == []
    assert client.get("/stock/low", params={"include_inactive": True}).json() == [
        {"product_id": 7, "total": 1, "missing": 9}
    ]


def test_low_stock_filtra_por_almacen_inactivo(client):
    _wh(client, "lima")
    _wh(client, "cusco", active=False)
    _stock(client, 1, "lima", 5)
    _stock(client, 1, "cusco", 100)
    assert client.get("/stock/low", params={"warehouse": "cusco"}).json() == []
    assert client.get("/stock/low", params={"warehouse": "cusco", "threshold": 200}).json() == [
        {"product_id": 1, "total": 100, "missing": 100}
    ]


def test_low_stock_empate_ordena_por_producto(client):
    _wh(client, "lima")
    _stock(client, 9, "lima", 3)
    _stock(client, 4, "lima", 3)
    _stock(client, 5, "lima", 1)
    assert client.get("/stock/low", params={"threshold": 4}).json() == [
        {"product_id": 5, "total": 1, "missing": 3},
        {"product_id": 4, "total": 3, "missing": 1},
        {"product_id": 9, "total": 3, "missing": 1},
    ]


def test_low_stock_umbral_cero(client):
    _wh(client, "lima")
    _stock(client, 1, "lima", 0)
    assert client.get("/stock/low", params={"threshold": 0}).json() == []


def test_low_stock_validaciones(client):
    _wh(client, "lima")
    assert client.get("/stock/low", params={"threshold": -1}).status_code == 422
    assert client.get("/stock/low", params={"warehouse": "nope"}).status_code == 404


def test_stock_totals_sigue_sumando_inactivos(client):
    _wh(client, "lima")
    _wh(client, "cusco", active=False)
    _stock(client, 1, "lima", 5)
    _stock(client, 1, "cusco", 100)
    assert client.get("/stock/totals").json() == [{"product_id": 1, "total": 105}]
