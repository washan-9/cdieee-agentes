"""Pruebas de aceptación P3 (agregadas para verificar los criterios)."""


def _mov(client, pid, typ, qty):
    return client.post("/movements", json={"product_id": pid, "type": typ, "quantity": qty})


def test_producto_sin_movimientos(client):
    assert client.get("/balance/7").json() == {"product_id": 7, "balance": 0}
    assert client.get("/products/7/kardex").json() == []


def test_saldo_negativo_rechazado_sin_rastro(client):
    assert _mov(client, 1, "OUT", 5).status_code == 400
    assert _mov(client, 1, "OUT", 5).json() == {"detail": "insufficient_stock"}
    assert client.get("/movements").json() == []
    assert client.get("/balance/1").json()["balance"] == 0
    assert client.get("/products/1/kardex").json() == []
    assert _mov(client, 1, "IN", 10).json()["id"] == 1


def test_cantidad_invalida(client):
    assert _mov(client, 1, "IN", 0).status_code == 422
    assert _mov(client, 1, "IN", -3).status_code == 422


def test_reversion_unica_y_no_revertible(client):
    _mov(client, 1, "IN", 10)
    r = client.post("/movements/1/revert")
    assert r.status_code == 201 and r.json()["id"] == 2
    assert client.get("/movements/1").json()["reverted_by"] == 2
    assert client.get("/movements/2").json()["reverted_by"] is None
    again = client.post("/movements/1/revert")
    assert again.status_code == 409 and again.json() == {"detail": "already_reverted"}
    rev = client.post("/movements/2/revert")
    assert rev.status_code == 409 and rev.json() == {"detail": "cannot_revert_reversal"}


def test_reversion_que_dejaria_negativo(client):
    _mov(client, 2, "IN", 5)
    _mov(client, 2, "OUT", 5)
    resp = client.post("/movements/1/revert")
    assert resp.status_code == 400 and resp.json() == {"detail": "insufficient_stock"}
    assert client.get("/movements/1").json()["reverted_by"] is None
    assert client.get("/balance/2").json()["balance"] == 0
    assert _mov(client, 2, "IN", 1).json()["id"] == 3
