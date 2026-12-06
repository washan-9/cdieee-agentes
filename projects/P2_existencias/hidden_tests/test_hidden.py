"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _wh(client, code, active=True):
    client.post("/warehouses", json={"code": code, "name": code.upper(), "active": active})


def _set(client, pid, wh, qty):
    assert client.put(f"/stock/{pid}/{wh}", json={"quantity": qty}).status_code == 200


def _low(client, **params):
    return client.get("/stock/low", params=params)


def _setup(client):
    _wh(client, "lima")
    _wh(client, "cusco")
    _wh(client, "piura", active=False)


def test_suma_entre_almacenes_activos(client):
    _setup(client)
    _set(client, 1, "lima", 4)
    _set(client, 1, "cusco", 3)
    _set(client, 2, "lima", 50)
    r = _low(client, threshold=10)
    assert r.status_code == 200
    assert r.json() == [{"product_id": 1, "total": 7, "missing": 3}]


def test_excluye_almacenes_inactivos_por_defecto(client):
    _setup(client)
    _set(client, 1, "lima", 4)
    _set(client, 1, "piura", 20)
    assert _low(client, threshold=10).json() == [{"product_id": 1, "total": 4, "missing": 6}]


def test_include_inactive(client):
    _setup(client)
    _set(client, 1, "lima", 4)
    _set(client, 1, "piura", 20)
    _set(client, 2, "piura", 1)
    assert _low(client, threshold=10, include_inactive=True).json() == [{"product_id": 2, "total": 1, "missing": 9}]


def test_producto_solo_en_inactivos_no_aparece(client):
    _setup(client)
    _set(client, 3, "piura", 0)
    assert _low(client, threshold=10).json() == []


def test_filtro_por_almacen(client):
    _setup(client)
    _set(client, 1, "lima", 2)
    _set(client, 1, "cusco", 30)
    _set(client, 2, "cusco", 1)
    assert _low(client, threshold=5, warehouse="lima").json() == [{"product_id": 1, "total": 2, "missing": 3}]


def test_filtro_por_almacen_inactivo_cuenta(client):
    _setup(client)
    _set(client, 1, "piura", 2)
    assert _low(client, threshold=5, warehouse="piura").json() == [{"product_id": 1, "total": 2, "missing": 3}]


def test_almacen_inexistente_404(client):
    _setup(client)
    assert _low(client, warehouse="tacna").status_code == 404


def test_orden_y_desempate(client):
    _setup(client)
    _set(client, 9, "lima", 3)
    _set(client, 4, "lima", 3)
    _set(client, 6, "cusco", 1)
    _set(client, 7, "cusco", 0)
    ids = [x["product_id"] for x in _low(client, threshold=5).json()]
    assert ids == [7, 6, 4, 9]


def test_threshold_por_defecto_10_y_estricto(client):
    _setup(client)
    _set(client, 1, "lima", 9)
    _set(client, 2, "lima", 10)
    assert [x["product_id"] for x in _low(client).json()] == [1]


def test_threshold_negativo_422(client):
    _setup(client)
    assert _low(client, threshold=-1).status_code == 422


def test_refleja_transferencias_y_borrados(client):
    _setup(client)
    _set(client, 1, "lima", 10)
    client.post("/stock/transfer", json={"product_id": 1, "from_warehouse": "lima", "to_warehouse": "cusco", "quantity": 4})
    assert _low(client, threshold=11).json() == [{"product_id": 1, "total": 10, "missing": 1}]
    client.delete("/stock/1/cusco")
    assert _low(client, threshold=11).json() == [{"product_id": 1, "total": 6, "missing": 5}]


def test_regresion_endpoints_existentes(client):
    _setup(client)
    _set(client, 1, "lima", 5)
    _set(client, 1, "piura", 2)
    assert len(client.get("/stock/1").json()) == 2
    assert client.get("/stock/totals").json() == [{"product_id": 1, "total": 7}]
    assert len(client.get("/stock", params={"warehouse": "lima"}).json()) == 1
