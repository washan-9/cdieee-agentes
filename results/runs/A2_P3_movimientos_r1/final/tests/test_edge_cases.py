"""Pruebas de los criterios de aceptación de P3 (saldos, validaciones y reversiones)."""


def _mov(client, pid, typ, qty, ref=None):
    return client.post("/movements", json={"product_id": pid, "type": typ, "quantity": qty, "reference": ref})


def test_saldo_negativo_no_deja_rastro(client):
    _mov(client, 1, "IN", 5)
    r = _mov(client, 1, "OUT", 6)
    assert r.status_code == 400
    assert r.json() == {"detail": "insufficient_stock"}
    assert client.get("/balance/1").json() == {"product_id": 1, "balance": 5}
    assert [m["id"] for m in client.get("/movements").json()] == [1]
    assert [l["movement_id"] for l in client.get("/products/1/kardex").json()] == [1]
    # el id rechazado no se consume
    assert _mov(client, 1, "OUT", 5).json()["id"] == 2


def test_cantidad_invalida(client):
    assert _mov(client, 1, "IN", 0).status_code == 422
    assert _mov(client, 1, "IN", -3).status_code == 422
    assert client.get("/movements").json() == []


def test_producto_sin_movimientos(client):
    assert client.get("/balance/7").json() == {"product_id": 7, "balance": 0}
    assert client.get("/products/7/kardex").json() == []


def test_reversion_unica(client):
    _mov(client, 1, "IN", 10)
    r1 = client.post("/movements/1/revert")
    assert r1.status_code == 201
    assert r1.json()["reverted_by"] is None
    assert client.get("/movements/1").json()["reverted_by"] == r1.json()["id"]
    r2 = client.post("/movements/1/revert")
    assert r2.status_code == 409
    assert r2.json() == {"detail": "already_reverted"}
    assert client.get("/balance/1").json()["balance"] == 0
    assert len(client.get("/movements").json()) == 2


def test_no_revertir_reversion(client):
    _mov(client, 1, "IN", 10)
    rid = client.post("/movements/1/revert").json()["id"]
    r = client.post(f"/movements/{rid}/revert")
    assert r.status_code == 409
    assert r.json() == {"detail": "cannot_revert_reversal"}


def test_reversion_insuficiente_no_marca_original(client):
    _mov(client, 1, "IN", 10)
    _mov(client, 1, "OUT", 8)
    r = client.post("/movements/1/revert")
    assert r.status_code == 400
    assert r.json() == {"detail": "insufficient_stock"}
    assert client.get("/movements/1").json()["reverted_by"] is None
    assert client.get("/balance/1").json()["balance"] == 2
    assert len(client.get("/movements").json()) == 2
    # reponiendo stock, la reversión vuelve a ser posible
    _mov(client, 1, "IN", 8)
    assert client.post("/movements/1/revert").status_code == 201
    assert client.get("/balance/1").json()["balance"] == 0


def test_reverted_by_en_listados(client):
    _mov(client, 1, "IN", 10)
    client.post("/movements/1/revert")
    movs = client.get("/movements").json()
    assert movs[0]["reverted_by"] == 2
    assert movs[1]["reverted_by"] is None
    assert movs[1]["reverts"] == 1
