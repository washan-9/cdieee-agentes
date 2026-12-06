"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _set(client, pid, wh, qty):
    assert client.put(f"/stock/{pid}/{wh}", json={"quantity": qty}).status_code == 200


def test_suma_entre_almacenes(client):
    _set(client, 1, "lima", 4)
    _set(client, 1, "cusco", 3)
    _set(client, 2, "lima", 50)
    r = client.get("/stock/low", params={"threshold": 10})
    assert r.status_code == 200
    assert r.json() == [{"product_id": 1, "total": 7}]


def test_orden_por_total_ascendente(client):
    _set(client, 1, "lima", 8)
    _set(client, 2, "lima", 2)
    _set(client, 3, "lima", 5)
    ids = [x["product_id"] for x in client.get("/stock/low", params={"threshold": 10}).json()]
    assert ids == [2, 3, 1]


def test_desempate_por_product_id(client):
    _set(client, 9, "lima", 3)
    _set(client, 4, "lima", 3)
    _set(client, 6, "cusco", 1)
    data = client.get("/stock/low", params={"threshold": 5}).json()
    assert data == [
        {"product_id": 6, "total": 1},
        {"product_id": 4, "total": 3},
        {"product_id": 9, "total": 3},
    ]


def test_threshold_por_defecto_10_y_estricto(client):
    _set(client, 1, "lima", 9)
    _set(client, 2, "lima", 10)
    data = client.get("/stock/low").json()
    assert data == [{"product_id": 1, "total": 9}]


def test_threshold_negativo_422(client):
    assert client.get("/stock/low", params={"threshold": -1}).status_code == 422


def test_lista_vacia_si_ninguno_bajo(client):
    _set(client, 1, "lima", 100)
    r = client.get("/stock/low", params={"threshold": 10})
    assert r.status_code == 200
    assert r.json() == []


def test_regresion_endpoints_existentes(client):
    _set(client, 1, "lima", 5)
    _set(client, 1, "cusco", 2)
    assert len(client.get("/stock/1").json()) == 2
    assert len(client.get("/stock").json()) == 2
    assert client.get("/stock/1").json()[0]["product_id"] == 1
