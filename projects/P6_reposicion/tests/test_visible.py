"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def _params(**kw):
    data = {"avg_daily_demand": 2, "lead_time_days": 5, "safety_stock": 0, "on_hand": 100}
    data.update(kw)
    return data


def test_registrar_parametros(client):
    r = client.put("/products/1/params", json=_params())
    assert r.status_code == 200
    assert r.json()["id"] == 1


def test_status_sin_reposicion(client):
    client.put("/products/1/params", json=_params(on_hand=100))
    r = client.get("/products/1/status")
    assert r.status_code == 200
    assert r.json()["needs_reorder"] is False


def test_status_producto_inexistente_404(client):
    assert client.get("/products/99/status").status_code == 404


def test_alerta_producto_sin_stock(client):
    client.put("/products/1/params", json=_params(on_hand=0))
    client.put("/products/2/params", json=_params(on_hand=500))
    assert client.get("/alerts").json() == [1]
