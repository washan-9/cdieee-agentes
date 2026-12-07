"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def _wh(client, code, active=True):
    assert client.post("/warehouses", json={"code": code, "name": code.upper(), "active": active}).status_code == 201


def test_almacenes(client):
    _wh(client, "lima")
    assert client.post("/warehouses", json={"code": "lima", "name": "X"}).status_code == 409
    r = client.patch("/warehouses/lima", json={"active": False})
    assert r.json()["active"] is False


def test_fijar_cantidad_requiere_almacen(client):
    _wh(client, "lima")
    assert client.put("/stock/1/lima", json={"quantity": 5}).json() == {"product_id": 1, "warehouse": "lima", "quantity": 5}
    assert client.put("/stock/1/cusco", json={"quantity": 5}).status_code == 404


def test_transferencia(client):
    _wh(client, "lima")
    _wh(client, "cusco")
    client.put("/stock/1/lima", json={"quantity": 10})
    r = client.post("/stock/transfer", json={"product_id": 1, "from_warehouse": "lima", "to_warehouse": "cusco", "quantity": 4})
    assert r.status_code == 200
    assert [e["quantity"] for e in r.json()] == [6, 4]


def test_stock_por_producto_y_totales(client):
    _wh(client, "lima")
    _wh(client, "cusco")
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/1/cusco", json={"quantity": 3})
    client.put("/stock/2/lima", json={"quantity": 7})
    assert len(client.get("/stock/1").json()) == 2
    assert client.get("/stock/totals").json() == [{"product_id": 1, "total": 8}, {"product_id": 2, "total": 7}]
