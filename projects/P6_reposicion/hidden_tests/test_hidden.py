"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _params(**kw):
    data = {"avg_daily_demand": 2, "lead_time_days": 5, "safety_stock": 0, "on_hand": 100}
    data.update(kw)
    return data


def test_formula_con_ceil(client):
    client.put("/products/1/params", json=_params(avg_daily_demand=2.5, lead_time_days=3, safety_stock=2))
    assert client.get("/products/1/status").json()["reorder_point"] == 10


def test_safety_stock_en_ambos_endpoints(client):
    # demanda en lead time = 10, safety = 5 -> punto de reorden 15; on_hand 12 debe alertar
    client.put("/products/1/params", json=_params(safety_stock=5, on_hand=12))
    assert client.get("/products/1/status").json()["needs_reorder"] is True
    assert client.get("/alerts").json() == [1]


def test_alerts_consistente_con_status(client):
    casos = [(1, 3, 0, 4), (2, 1.5, 2, 7), (3, 4, 1, 1), (4, 0.3, 4, 50), (5, 2, 3, 9)]
    for pid, demanda, lead, on_hand in casos:
        client.put(f"/products/{pid}/params",
                   json=_params(avg_daily_demand=demanda, lead_time_days=lead, safety_stock=3, on_hand=on_hand))
    esperados = [pid for pid, *_ in casos if client.get(f"/products/{pid}/status").json()["needs_reorder"]]
    assert client.get("/alerts").json() == sorted(esperados)


def test_borde_on_hand_igual_a_punto_de_reorden(client):
    client.put("/products/1/params", json=_params(safety_stock=3, on_hand=13))
    assert client.get("/products/1/status").json()["needs_reorder"] is True
    assert client.get("/alerts").json() == [1]


def test_alerts_ordenado(client):
    for pid in (7, 2, 5):
        client.put(f"/products/{pid}/params", json=_params(on_hand=0))
    assert client.get("/alerts").json() == [2, 5, 7]


def test_parametros_negativos_422(client):
    for campo in ("avg_daily_demand", "lead_time_days", "safety_stock", "on_hand"):
        r = client.put("/products/1/params", json=_params(**{campo: -1}))
        assert r.status_code == 422, campo


def test_regresion_404_y_registro(client):
    assert client.get("/products/42/status").status_code == 404
    r = client.put("/products/3/params", json=_params())
    assert r.status_code == 200
    assert r.json()["on_hand"] == 100
    assert client.get("/products/3/status").json()["reorder_point"] == 10
