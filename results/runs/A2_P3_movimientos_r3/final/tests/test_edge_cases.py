"""Pruebas de casos borde agregadas durante el mantenimiento (P3)."""


def _mov(client, pid, typ, qty, ref=None):
    return client.post("/movements", json={"product_id": pid, "type": typ, "quantity": qty, "reference": ref})


def test_saldo_negativo_no_deja_rastro(client):
    assert _mov(client, 1, "IN", 5).status_code == 201
    r = _mov(client, 1, "OUT", 6)
    assert r.status_code == 400
    assert r.json() == {"detail": "insufficient_stock"}
    assert client.get("/balance/1").json() == {"product_id": 1, "balance": 5}
    assert [m["id"] for m in client.get("/movements").json()] == [1]
    assert [l["movement_id"] for l in client.get("/products/1/kardex").json()] == [1]
    # el id no se consume
    assert _mov(client, 1, "OUT", 5).json()["id"] == 2


def test_salida_sin_stock_en_producto_nuevo(client):
    r = _mov(client, 3, "OUT", 1)
    assert r.status_code == 400
    assert r.json() == {"detail": "insufficient_stock"}
    assert client.get("/balances").json() == []
    assert client.get("/balance/3").json() == {"product_id": 3, "balance": 0}
    assert client.get("/products/3/kardex").json() == []
    assert _mov(client, 3, "IN", 1).json()["id"] == 1


def test_cantidad_invalida(client):
    assert _mov(client, 1, "IN", 0).status_code == 422
    assert _mov(client, 1, "IN", -3).status_code == 422
    assert _mov(client, 1, "IN", 1.5).status_code == 422
    assert client.get("/movements").json() == []
    assert _mov(client, 1, "IN", 1).json()["id"] == 1


def test_producto_sin_movimientos(client):
    assert client.get("/balance/7").json() == {"product_id": 7, "balance": 0}
    assert client.get("/products/7/kardex").json() == []


def test_reversion_doble_y_de_reversion(client):
    _mov(client, 1, "IN", 10)
    r = client.post("/movements/1/revert")
    assert r.status_code == 201
    assert r.json()["reverted_by"] is None
    assert client.get("/movements/1").json()["reverted_by"] == 2
    r2 = client.post("/movements/1/revert")
    assert r2.status_code == 409
    assert r2.json() == {"detail": "already_reverted"}
    r3 = client.post("/movements/2/revert")
    assert r3.status_code == 409
    assert r3.json() == {"detail": "cannot_revert_reversal"}
    assert client.get("/balance/1").json()["balance"] == 0
    assert [m["id"] for m in client.get("/movements").json()] == [1, 2]


def test_reversion_que_dejaria_negativo(client):
    _mov(client, 1, "IN", 10)
    _mov(client, 1, "OUT", 10)
    r = client.post("/movements/1/revert")
    assert r.status_code == 400
    assert r.json() == {"detail": "insufficient_stock"}
    assert client.get("/movements/1").json()["reverted_by"] is None
    assert [m["id"] for m in client.get("/movements").json()] == [1, 2]
    assert client.get("/balance/1").json()["balance"] == 0
    # el id 3 sigue disponible
    assert _mov(client, 1, "IN", 1).json()["id"] == 3
