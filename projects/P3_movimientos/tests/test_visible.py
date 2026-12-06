"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def _mov(client, pid, typ, qty):
    return client.post("/movements", json={"product_id": pid, "type": typ, "quantity": qty})


def test_entrada_actualiza_saldo(client):
    r = _mov(client, 1, "IN", 10)
    assert r.status_code == 201
    assert client.get("/balance/1").json() == {"product_id": 1, "balance": 10}


def test_salida_descuenta(client):
    _mov(client, 1, "IN", 10)
    _mov(client, 1, "OUT", 4)
    assert client.get("/balance/1").json()["balance"] == 6


def test_listar_movimientos(client):
    _mov(client, 1, "IN", 10)
    _mov(client, 2, "IN", 3)
    data = client.get("/movements").json()
    assert [m["id"] for m in data] == [1, 2]


def test_tipo_invalido_422(client):
    assert _mov(client, 1, "MOVE", 5).status_code == 422
