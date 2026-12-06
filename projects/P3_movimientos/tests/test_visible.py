"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def _mov(client, pid, typ, qty, ref=None):
    return client.post("/movements", json={"product_id": pid, "type": typ, "quantity": qty, "reference": ref})


def test_entrada_y_salida_actualizan_saldo(client):
    assert _mov(client, 1, "IN", 10).status_code == 201
    _mov(client, 1, "OUT", 4)
    assert client.get("/balance/1").json() == {"product_id": 1, "balance": 6}


def test_listar_con_filtros(client):
    _mov(client, 1, "IN", 10)
    _mov(client, 2, "IN", 3)
    _mov(client, 1, "OUT", 2)
    assert [m["id"] for m in client.get("/movements").json()] == [1, 2, 3]
    assert [m["id"] for m in client.get("/movements", params={"product_id": 1, "type": "OUT"}).json()] == [3]


def test_revertir_movimiento(client):
    _mov(client, 1, "IN", 10)
    r = client.post("/movements/1/revert")
    assert r.status_code == 201
    assert r.json()["type"] == "OUT"
    assert r.json()["reverts"] == 1
    assert client.get("/balance/1").json()["balance"] == 0


def test_kardex(client):
    _mov(client, 1, "IN", 10)
    _mov(client, 1, "OUT", 3)
    assert [l["balance_after"] for l in client.get("/products/1/kardex").json()] == [10, 7]


def test_tipo_invalido_y_404(client):
    assert _mov(client, 1, "MOVE", 5).status_code == 422
    assert client.get("/movements/99").status_code == 404
