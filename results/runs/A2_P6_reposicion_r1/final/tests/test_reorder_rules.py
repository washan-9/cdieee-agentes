"""Pruebas de las reglas de reposición: cálculo único, activos, orden y validaciones."""
import math


def _params(**kw):
    data = {"supplier": "acme", "avg_daily_demand": 2, "lead_time_days": 5,
            "safety_stock": 0, "on_hand": 100}
    data.update(kw)
    return data


def test_negativos_422(client):
    for field in ("avg_daily_demand", "lead_time_days", "safety_stock", "on_hand", "review_period_days"):
        r = client.put("/products/1/params", json=_params(**{field: -1}))
        assert r.status_code == 422, field
        assert "detail" in r.json()
    client.put("/products/1/params", json=_params())
    assert client.patch("/products/1/on_hand", json={"on_hand": -5}).status_code == 422


def test_no_finitos_422(client):
    raw = '{"supplier":"acme","avg_daily_demand":Infinity,"lead_time_days":5,"safety_stock":0,"on_hand":1}'
    r = client.put("/products/1/params", content=raw, headers={"content-type": "application/json"})
    assert r.status_code == 422, r.text
    raw = '{"supplier":"acme","avg_daily_demand":2,"lead_time_days":NaN,"safety_stock":0,"on_hand":1}'
    r = client.put("/products/1/params", content=raw, headers={"content-type": "application/json"})
    assert r.status_code == 422, r.text


def test_borde_igualdad_y_formula(client):
    # reorder_point = ceil(2 * 5) + 3 = 13
    client.put("/products/1/params", json=_params(on_hand=13, safety_stock=3))
    assert client.get("/products/1/status").json() == {
        "id": 1, "on_hand": 13, "reorder_point": 13, "needs_reorder": True}
    assert client.get("/alerts").json() == [1]
    line = client.get("/reports/reorder").json()[0]
    assert line["order_qty"] == 13 + math.ceil(2 * 7) - 13
    client.patch("/products/1/on_hand", json={"on_hand": 14})
    assert client.get("/products/1/status").json()["needs_reorder"] is False
    assert client.get("/alerts").json() == []


def test_inactivos_y_orden(client):
    client.put("/products/5/params", json=_params(on_hand=0))
    client.put("/products/2/params", json=_params(on_hand=0))
    client.put("/products/3/params", json=_params(on_hand=0, active=False))
    assert client.get("/alerts").json() == [2, 5]
    assert client.get("/suppliers/acme/alerts").json() == [2, 5]
    assert [line["id"] for line in client.get("/reports/reorder").json()] == [2, 5]
    assert client.get("/products/3/status").json()["needs_reorder"] is True


def test_consistencia_status_alertas(client):
    for i, on_hand in enumerate([0, 5, 10, 11, 20], start=1):
        client.put(f"/products/{i}/params", json=_params(on_hand=on_hand, safety_stock=1))
    status = {i: client.get(f"/products/{i}/status").json()["needs_reorder"] for i in range(1, 6)}
    assert client.get("/alerts").json() == [i for i in range(1, 6) if status[i]]


def test_demanda_cero(client):
    client.put("/products/1/params", json=_params(avg_daily_demand=0, on_hand=0))
    status = client.get("/products/1/status").json()
    assert status["reorder_point"] == 0 and status["needs_reorder"] is True
    assert client.get("/reports/reorder").json()[0]["order_qty"] == 0
