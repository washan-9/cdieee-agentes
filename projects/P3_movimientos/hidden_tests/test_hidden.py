"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _mov(client, pid, typ, qty):
    return client.post("/movements", json={"product_id": pid, "type": typ, "quantity": qty})


def test_out_excedente_400_con_detail(client):
    _mov(client, 1, "IN", 5)
    r = _mov(client, 1, "OUT", 6)
    assert r.status_code == 400
    assert r.json() == {"detail": "insufficient_stock"}


def test_out_rechazado_no_deja_rastro(client):
    _mov(client, 1, "IN", 5)
    _mov(client, 1, "OUT", 6)
    _mov(client, 2, "OUT", 1)
    assert client.get("/balance/1").json()["balance"] == 5
    assert len(client.get("/movements").json()) == 1
    assert [l["balance_after"] for l in client.get("/products/1/kardex").json()] == [5]


def test_ids_no_se_consumen_al_rechazar(client):
    _mov(client, 1, "IN", 5)
    _mov(client, 1, "OUT", 50)
    assert _mov(client, 1, "OUT", 2).json()["id"] == 2


def test_quantity_no_positiva_422(client):
    assert _mov(client, 1, "IN", 0).status_code == 422
    assert _mov(client, 1, "IN", -3).status_code == 422
    assert _mov(client, 1, "OUT", -3).status_code == 422
    assert client.get("/movements").json() == []


def test_balance_y_kardex_sin_movimientos(client):
    r = client.get("/balance/42")
    assert r.status_code == 200
    assert r.json() == {"product_id": 42, "balance": 0}
    r = client.get("/products/42/kardex")
    assert r.status_code == 200
    assert r.json() == []


def test_revertir_dos_veces_409(client):
    _mov(client, 1, "IN", 10)
    assert client.post("/movements/1/revert").status_code == 201
    r = client.post("/movements/1/revert")
    assert r.status_code == 409
    assert r.json() == {"detail": "already_reverted"}
    assert client.get("/balance/1").json()["balance"] == 0


def test_no_se_revierte_una_reversion(client):
    _mov(client, 1, "IN", 10)
    rid = client.post("/movements/1/revert").json()["id"]
    r = client.post(f"/movements/{rid}/revert")
    assert r.status_code == 409
    assert r.json() == {"detail": "cannot_revert_reversal"}


def test_reverted_by(client):
    _mov(client, 1, "IN", 10)
    assert client.get("/movements/1").json()["reverted_by"] is None
    rid = client.post("/movements/1/revert").json()["id"]
    assert client.get("/movements/1").json()["reverted_by"] == rid
    assert client.get(f"/movements/{rid}").json()["reverted_by"] is None


def test_revertir_entrada_sin_saldo_400(client):
    _mov(client, 1, "IN", 10)
    _mov(client, 1, "OUT", 8)
    r = client.post("/movements/1/revert")
    assert r.status_code == 400
    assert r.json() == {"detail": "insufficient_stock"}
    assert client.get("/balance/1").json()["balance"] == 2
    assert client.get("/movements/1").json()["reverted_by"] is None
    assert len(client.get("/movements").json()) == 2


def test_revertir_salida_devuelve_stock(client):
    _mov(client, 1, "IN", 10)
    _mov(client, 1, "OUT", 4)
    r = client.post("/movements/2/revert")
    assert r.json()["type"] == "IN"
    assert client.get("/balance/1").json()["balance"] == 10


def test_revertir_inexistente_404(client):
    assert client.post("/movements/99/revert").status_code == 404


def test_regresion_saldos_y_salida_hasta_cero(client):
    _mov(client, 2, "IN", 3)
    _mov(client, 1, "IN", 10)
    assert _mov(client, 1, "OUT", 10).status_code == 201
    assert client.get("/balances").json() == [{"product_id": 1, "balance": 0}, {"product_id": 2, "balance": 3}]
