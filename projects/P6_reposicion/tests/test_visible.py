"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def _params(**kw):
    data = {"supplier": "acme", "avg_daily_demand": 2, "lead_time_days": 5, "safety_stock": 0, "on_hand": 100}
    data.update(kw)
    return data


def test_registrar_parametros(client):
    r = client.put("/products/1/params", json=_params())
    assert r.status_code == 200
    assert r.json()["id"] == 1
    assert r.json()["review_period_days"] == 7


def test_status_sin_reposicion_y_404(client):
    client.put("/products/1/params", json=_params(on_hand=100))
    assert client.get("/products/1/status").json()["needs_reorder"] is False
    assert client.get("/products/99/status").status_code == 404


def test_actualizar_existencia(client):
    client.put("/products/1/params", json=_params())
    assert client.patch("/products/1/on_hand", json={"on_hand": 0}).json()["on_hand"] == 0
    assert client.get("/products/1/status").json()["needs_reorder"] is True


def test_alertas_producto_sin_stock(client):
    client.put("/products/1/params", json=_params(on_hand=0))
    client.put("/products/2/params", json=_params(on_hand=500))
    client.put("/products/3/params", json=_params(on_hand=0, supplier="otro"))
    assert client.get("/alerts").json() == [1, 3]
    assert client.get("/suppliers/acme/alerts").json() == [1]


def test_reporte_incluye_producto_sin_stock(client):
    client.put("/products/1/params", json=_params(on_hand=0))
    client.put("/products/2/params", json=_params(on_hand=500))
    assert [l["id"] for l in client.get("/reports/reorder").json()] == [1]
