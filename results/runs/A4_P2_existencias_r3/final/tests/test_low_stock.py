"""Pruebas del endpoint GET /stock/low (existencias bajas por almacén)."""


def _wh(client, code, active=True):
    assert client.post("/warehouses", json={"code": code, "name": code.upper(), "active": active}).status_code == 201


def _setup(client):
    _wh(client, "lima")
    _wh(client, "cusco")
    _wh(client, "viejo", active=False)
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/1/cusco", json={"quantity": 3})
    client.put("/stock/2/lima", json={"quantity": 0})
    client.put("/stock/3/viejo", json={"quantity": 1})
    client.put("/stock/4/lima", json={"quantity": 20})


def test_solo_almacenes_activos_por_defecto(client):
    _setup(client)
    assert client.get("/stock/low").json() == [
        {"product_id": 2, "total": 0, "missing": 10},
        {"product_id": 1, "total": 8, "missing": 2},
    ]


def test_incluye_inactivos(client):
    _setup(client)
    assert client.get("/stock/low", params={"include_inactive": True}).json() == [
        {"product_id": 2, "total": 0, "missing": 10},
        {"product_id": 3, "total": 1, "missing": 9},
        {"product_id": 1, "total": 8, "missing": 2},
    ]


def test_almacen_concreto_activo_o_no(client):
    _setup(client)
    assert client.get("/stock/low", params={"warehouse": "viejo"}).json() == [
        {"product_id": 3, "total": 1, "missing": 9},
    ]
    assert client.get("/stock/low", params={"warehouse": "lima"}).json() == [
        {"product_id": 2, "total": 0, "missing": 10},
        {"product_id": 1, "total": 5, "missing": 5},
    ]


def test_warehouse_tiene_precedencia_sobre_include_inactive(client):
    _setup(client)
    # Con warehouse solo se considera ese almacén, aunque include_inactive sea True.
    assert client.get(
        "/stock/low", params={"warehouse": "viejo", "include_inactive": True}
    ).json() == [
        {"product_id": 3, "total": 1, "missing": 9},
    ]
    # El producto 1 (lima+cusco) y el 2 (lima) no aparecen: no tienen stock en "viejo".
    assert client.get(
        "/stock/low", params={"warehouse": "lima", "include_inactive": True}
    ).json() == [
        {"product_id": 2, "total": 0, "missing": 10},
        {"product_id": 1, "total": 5, "missing": 5},
    ]


def test_empate_de_total_ordena_por_product_id(client):
    _wh(client, "lima")
    client.put("/stock/7/lima", json={"quantity": 0})
    client.put("/stock/3/lima", json={"quantity": 0})
    client.put("/stock/5/lima", json={"quantity": 0})
    assert client.get("/stock/low").json() == [
        {"product_id": 3, "total": 0, "missing": 10},
        {"product_id": 5, "total": 0, "missing": 10},
        {"product_id": 7, "total": 0, "missing": 10},
    ]


def test_umbral_estricto_y_orden(client):
    _setup(client)
    assert client.get("/stock/low", params={"threshold": 0}).json() == []
    assert client.get("/stock/low", params={"threshold": 3}).json() == [
        {"product_id": 2, "total": 0, "missing": 3},
    ]
    assert client.get("/stock/low", params={"threshold": 8}).json() == [
        {"product_id": 2, "total": 0, "missing": 8},
    ]


def test_errores(client):
    _setup(client)
    assert client.get("/stock/low", params={"warehouse": "nope"}).status_code == 404
    assert client.get("/stock/low", params={"threshold": -1}).status_code == 422
