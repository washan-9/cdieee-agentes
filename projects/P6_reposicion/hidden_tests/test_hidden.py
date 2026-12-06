"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _params(**kw):
    data = {"supplier": "acme", "avg_daily_demand": 2, "lead_time_days": 5, "safety_stock": 0, "on_hand": 100}
    data.update(kw)
    return data


def _put(client, pid, **kw):
    assert client.put(f"/products/{pid}/params", json=_params(**kw)).status_code == 200


def test_formula_con_ceil_y_safety(client):
    _put(client, 1, avg_daily_demand=2.5, lead_time_days=3, safety_stock=2)
    assert client.get("/products/1/status").json()["reorder_point"] == 10


def test_safety_stock_en_alertas(client):
    _put(client, 1, safety_stock=5, on_hand=12)
    assert client.get("/products/1/status").json()["needs_reorder"] is True
    assert client.get("/alerts").json() == [1]


def test_borde_on_hand_igual_a_punto_de_reorden(client):
    _put(client, 1, safety_stock=3, on_hand=13)
    assert client.get("/products/1/status").json()["needs_reorder"] is True
    assert client.get("/alerts").json() == [1]
    assert client.get("/suppliers/acme/alerts").json() == [1]
    assert [l["id"] for l in client.get("/reports/reorder").json()] == [1]


def test_reporte_usa_ceil(client):
    # 2.1 × 3 = 6.3 → ceil = 7 (round daría 6); on_hand 7 debe aparecer en el reporte
    _put(client, 1, avg_daily_demand=2.1, lead_time_days=3, safety_stock=0, on_hand=7, review_period_days=2)
    lines = client.get("/reports/reorder").json()
    assert lines == [{"id": 1, "supplier": "acme", "on_hand": 7, "reorder_point": 7, "order_qty": 5}]


def test_order_qty(client):
    # rp = ceil(2×5)+3 = 13; revisión = ceil(2×7) = 14; pedido = 13 + 14 − 4 = 23
    _put(client, 1, safety_stock=3, on_hand=4)
    assert client.get("/reports/reorder").json()[0]["order_qty"] == 23


def test_consistencia_entre_endpoints(client):
    casos = [(1, 3, 0, 4, "acme"), (2, 1.5, 2, 7, "beta"), (3, 4, 1, 1, "acme"),
             (4, 0.3, 4, 50, "beta"), (5, 2, 3, 9, "acme"), (6, 2.1, 3, 9, "beta")]
    for pid, demanda, lead, on_hand, supplier in casos:
        _put(client, pid, avg_daily_demand=demanda, lead_time_days=lead, safety_stock=3,
             on_hand=on_hand, supplier=supplier)
    esperados = [pid for pid, *_ in casos if client.get(f"/products/{pid}/status").json()["needs_reorder"]]
    assert client.get("/alerts").json() == esperados
    assert [l["id"] for l in client.get("/reports/reorder").json()] == esperados
    beta = [pid for pid, *_, sup in casos if sup == "beta" and pid in esperados]
    assert client.get("/suppliers/beta/alerts").json() == beta


def test_listas_ordenadas_por_id(client):
    for pid in (7, 2, 5):
        _put(client, pid, on_hand=0)
    assert client.get("/alerts").json() == [2, 5, 7]
    assert [l["id"] for l in client.get("/reports/reorder").json()] == [2, 5, 7]


def test_inactivos_fuera_de_alertas_y_reporte(client):
    _put(client, 1, on_hand=0, active=False)
    _put(client, 2, on_hand=0)
    assert client.get("/alerts").json() == [2]
    assert client.get("/suppliers/acme/alerts").json() == [2]
    assert [l["id"] for l in client.get("/reports/reorder").json()] == [2]
    assert client.get("/products/1/status").json()["needs_reorder"] is True


def test_parametros_negativos_422(client):
    for campo in ("avg_daily_demand", "lead_time_days", "safety_stock", "on_hand", "review_period_days"):
        r = client.put("/products/1/params", json=_params(**{campo: -1}))
        assert r.status_code == 422, campo


def test_on_hand_negativo_en_patch_422(client):
    _put(client, 1)
    assert client.patch("/products/1/on_hand", json={"on_hand": -5}).status_code == 422
    assert client.get("/products/1/status").json()["on_hand"] == 100


def test_regresion_404(client):
    assert client.get("/products/42/status").status_code == 404
    assert client.patch("/products/42/on_hand", json={"on_hand": 1}).status_code == 404
    assert client.get("/suppliers/nadie/alerts").json() == []


def test_regresion_registro(client):
    _put(client, 3)
    assert client.get("/products/3/status").json() == {
        "id": 3, "on_hand": 100, "reorder_point": 10, "needs_reorder": False}
