"""Pruebas de borde del cálculo de reposición (agregadas en la tarea P6)."""


def _params(**kw):
    data = {"supplier": "acme", "avg_daily_demand": 2, "lead_time_days": 5, "safety_stock": 0, "on_hand": 100}
    data.update(kw)
    return data


def test_parametros_negativos_422(client):
    assert client.put("/products/1/params", json=_params(avg_daily_demand=-1)).status_code == 422
    assert client.put("/products/1/params", json=_params(lead_time_days=-1)).status_code == 422
    assert client.put("/products/1/params", json=_params(safety_stock=-1)).status_code == 422
    assert client.put("/products/1/params", json=_params(on_hand=-1)).status_code == 422
    assert client.put("/products/1/params", json=_params(review_period_days=-1)).status_code == 422


def test_patch_on_hand_negativo_422(client):
    client.put("/products/1/params", json=_params())
    assert client.patch("/products/1/on_hand", json={"on_hand": -5}).status_code == 422
    assert client.patch("/products/99/on_hand", json={"on_hand": 1}).status_code == 404


def test_alertas_solo_activos_y_ordenadas(client):
    client.put("/products/5/params", json=_params(on_hand=0))
    client.put("/products/2/params", json=_params(on_hand=0))
    client.put("/products/3/params", json=_params(on_hand=0, active=False))
    assert client.get("/alerts").json() == [2, 5]
    assert client.get("/suppliers/acme/alerts").json() == [2, 5]
    assert [line["id"] for line in client.get("/reports/reorder").json()] == [2, 5]
    # El status sí informa de productos inactivos.
    assert client.get("/products/3/status").json()["needs_reorder"] is True


def test_formula_y_consistencia(client):
    client.put(
        "/products/1/params",
        json=_params(avg_daily_demand=1.5, lead_time_days=3, safety_stock=2, on_hand=7),
    )
    status = client.get("/products/1/status").json()
    assert status["reorder_point"] == 7  # ceil(1.5 * 3) + 2
    assert status["needs_reorder"] is True
    line = client.get("/reports/reorder").json()[0]
    assert line["reorder_point"] == status["reorder_point"]
    assert line["order_qty"] == 7 + 11 - 7  # ceil(1.5 * 7) = 11


def test_limite_exacto_del_punto_de_reorden(client):
    client.put("/products/1/params", json=_params(avg_daily_demand=2, lead_time_days=5, on_hand=10))
    assert client.get("/products/1/status").json()["needs_reorder"] is True
    client.patch("/products/1/on_hand", json={"on_hand": 11})
    assert client.get("/products/1/status").json()["needs_reorder"] is False


def test_demanda_cero(client):
    client.put(
        "/products/1/params",
        json=_params(avg_daily_demand=0, lead_time_days=0, safety_stock=0, on_hand=0),
    )
    status = client.get("/products/1/status").json()
    assert status["reorder_point"] == 0
    assert status["needs_reorder"] is True
    assert client.get("/reports/reorder").json()[0]["order_qty"] == 0
