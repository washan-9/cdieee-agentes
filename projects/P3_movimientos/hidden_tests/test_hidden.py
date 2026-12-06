"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _mov(client, pid, typ, qty):
    return client.post("/movements", json={"product_id": pid, "type": typ, "quantity": qty})


def test_out_excedente_400(client):
    _mov(client, 1, "IN", 5)
    assert _mov(client, 1, "OUT", 6).status_code == 400


def test_out_excedente_detail_exacto(client):
    _mov(client, 1, "IN", 5)
    r = _mov(client, 1, "OUT", 6)
    assert r.json() == {"detail": "insufficient_stock"}


def test_saldo_intacto_tras_rechazo(client):
    _mov(client, 1, "IN", 5)
    _mov(client, 1, "OUT", 6)
    assert client.get("/balance/1").json()["balance"] == 5


def test_movimiento_rechazado_no_se_lista(client):
    _mov(client, 1, "IN", 5)
    _mov(client, 1, "OUT", 99)
    _mov(client, 2, "OUT", 1)
    assert len(client.get("/movements").json()) == 1


def test_quantity_cero_o_negativa_422(client):
    assert _mov(client, 1, "IN", 0).status_code == 422
    assert _mov(client, 1, "IN", -3).status_code == 422
    assert _mov(client, 1, "OUT", -3).status_code == 422


def test_balance_cero_por_defecto(client):
    r = client.get("/balance/42")
    assert r.status_code == 200
    assert r.json() == {"product_id": 42, "balance": 0}


def test_regresion_in_out_hasta_cero(client):
    _mov(client, 1, "IN", 10)
    assert _mov(client, 1, "OUT", 10).status_code == 201
    assert client.get("/balance/1").json()["balance"] == 0
    assert len(client.get("/movements").json()) == 2
