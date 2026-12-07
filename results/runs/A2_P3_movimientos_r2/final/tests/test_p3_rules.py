"""Pruebas de las reglas de negocio de P3 (saldos, cantidades y reversiones)."""


def _mov(client, pid, typ, qty, ref=None):
    return client.post("/movements", json={"product_id": pid, "type": typ, "quantity": qty, "reference": ref})


def test_saldo_negativo_sin_rastro(client):
    _mov(client, 1, "IN", 5)
    r = _mov(client, 1, "OUT", 6)
    assert r.status_code == 400
    assert r.json() == {"detail": "insufficient_stock"}
    assert client.get("/balance/1").json() == {"product_id": 1, "balance": 5}
    assert [m["id"] for m in client.get("/movements").json()] == [1]
    assert [l["movement_id"] for l in client.get("/products/1/kardex").json()] == [1]
    # el id rechazado no se consume
    assert _mov(client, 1, "OUT", 5).json()["id"] == 2


def test_salida_sin_stock_previo(client):
    r = _mov(client, 7, "OUT", 1)
    assert r.status_code == 400
    assert client.get("/balance/7").json() == {"product_id": 7, "balance": 0}
    assert client.get("/products/7/kardex").json() == []
    assert client.get("/movements").json() == []


def test_cantidad_invalida(client):
    assert _mov(client, 1, "IN", 0).status_code == 422
    assert _mov(client, 1, "IN", -3).status_code == 422
    assert client.post("/movements", json={"product_id": 1, "type": "IN"}).status_code == 422
    assert client.get("/movements").json() == []


def test_producto_sin_movimientos(client):
    assert client.get("/balance/99").json() == {"product_id": 99, "balance": 0}
    assert client.get("/products/99/kardex").json() == []


def test_reversion_doble_y_de_reversion(client):
    _mov(client, 1, "IN", 10)
    r1 = client.post("/movements/1/revert")
    assert r1.status_code == 201
    assert r1.json()["reverted_by"] is None
    assert client.get("/movements/1").json()["reverted_by"] == r1.json()["id"]

    r2 = client.post("/movements/1/revert")
    assert r2.status_code == 409
    assert r2.json() == {"detail": "already_reverted"}

    r3 = client.post(f"/movements/{r1.json()['id']}/revert")
    assert r3.status_code == 409
    assert r3.json() == {"detail": "cannot_revert_reversal"}

    assert client.get("/balance/1").json()["balance"] == 0
    assert len(client.get("/movements").json()) == 2
    # los ids de los intentos rechazados no se consumen
    assert _mov(client, 1, "IN", 1).json()["id"] == r1.json()["id"] + 1


def test_reversion_insuficiente_no_marca_original(client):
    _mov(client, 1, "IN", 10)
    _mov(client, 1, "OUT", 8)
    r = client.post("/movements/1/revert")
    assert r.status_code == 400
    assert r.json() == {"detail": "insufficient_stock"}
    assert client.get("/movements/1").json()["reverted_by"] is None
    assert client.get("/balance/1").json()["balance"] == 2
    # tras reponer stock la reversión funciona
    _mov(client, 1, "IN", 8)
    r2 = client.post("/movements/1/revert")
    assert r2.status_code == 201
    assert client.get("/movements/1").json()["reverted_by"] == r2.json()["id"]


def test_reverted_by_en_listado(client):
    _mov(client, 1, "IN", 4)
    client.post("/movements/1/revert")
    movs = client.get("/movements").json()
    assert movs[0]["reverted_by"] == 2
    assert movs[1]["reverted_by"] is None
    assert movs[1]["reverts"] == 1


def test_revertir_inexistente_404(client):
    assert client.post("/movements/42/revert").status_code == 404


def test_reversion_de_salida(client):
    _mov(client, 1, "IN", 10)
    _mov(client, 1, "OUT", 4)
    r = client.post("/movements/2/revert")
    assert r.status_code == 201
    assert r.json()["type"] == "IN"
    assert client.get("/balance/1").json()["balance"] == 10
    assert [l["balance_after"] for l in client.get("/products/1/kardex").json()] == [10, 6, 10]
