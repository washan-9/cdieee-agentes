"""Pruebas de la cancelación (total y parcial) de reservas."""

from app.main import app


def _reserve(client, qty, customer="ana", pid=1):
    return client.post("/reservations", json={"product_id": pid, "quantity": qty, "customer": customer})


def test_cancelar_total_libera_stock(client):
    client.put("/stock/1", json={"available": 10})
    rid = _reserve(client, 4).json()["id"]
    r = client.delete(f"/reservations/{rid}")
    assert r.status_code == 200
    assert r.json()["status"] == "cancelled"
    assert r.json()["quantity"] == 4
    s = client.get("/stock/1").json()
    assert (s["available"], s["reserved"], s["consumed"]) == (10, 0, 0)


def test_cancelar_parcial_reduce_cantidad(client):
    client.put("/stock/1", json={"available": 10})
    rid = _reserve(client, 4).json()["id"]
    r = client.delete(f"/reservations/{rid}", params={"quantity": 1})
    assert r.status_code == 200
    assert (r.json()["status"], r.json()["quantity"]) == ("active", 3)
    s = client.get("/stock/1").json()
    assert (s["available"], s["reserved"]) == (7, 3)
    r = client.delete(f"/reservations/{rid}", params={"quantity": 3})
    assert (r.json()["status"], r.json()["quantity"]) == ("cancelled", 3)
    s = client.get("/stock/1").json()
    assert (s["available"], s["reserved"]) == (10, 0)


def test_cantidad_invalida_422_sin_cambios(client):
    client.put("/stock/1", json={"available": 10})
    rid = _reserve(client, 4).json()["id"]
    for qty in (5, 0, -1, "abc", "1.5", ""):
        assert client.delete(f"/reservations/{rid}", params={"quantity": qty}).status_code == 422
    s = client.get("/stock/1").json()
    assert (s["available"], s["reserved"]) == (6, 4)
    assert client.get(f"/reservations/{rid}").json()["quantity"] == 4


def test_errores_de_cancelacion(client):
    assert client.delete("/reservations/99").status_code == 404
    client.put("/stock/1", json={"available": 10})
    rid = _reserve(client, 4).json()["id"]
    client.post(f"/reservations/{rid}/confirm")
    r = client.delete(f"/reservations/{rid}")
    assert r.status_code == 409
    assert r.json() == {"detail": "already_confirmed"}
    s = client.get("/stock/1").json()
    assert (s["available"], s["reserved"], s["consumed"]) == (6, 0, 4)


def test_cancelada_no_se_cancela_ni_confirma_dos_veces(client):
    client.put("/stock/1", json={"available": 10})
    rid = _reserve(client, 4).json()["id"]
    client.delete(f"/reservations/{rid}")
    r = client.delete(f"/reservations/{rid}")
    assert r.status_code == 409
    assert r.json() == {"detail": "already_cancelled"}
    r = client.post(f"/reservations/{rid}/confirm")
    assert r.status_code == 409
    assert r.json() == {"detail": "reservation_cancelled"}
    s = client.get("/stock/1").json()
    assert (s["available"], s["reserved"], s["consumed"]) == (10, 0, 0)


def test_cancelaciones_parciales_sucesivas(client):
    client.put("/stock/1", json={"available": 10})
    rid = _reserve(client, 5).json()["id"]
    client.delete(f"/reservations/{rid}", params={"quantity": 2})
    client.delete(f"/reservations/{rid}", params={"quantity": 2})
    s = client.get("/stock/1").json()
    assert (s["available"], s["reserved"]) == (9, 1)
    r = client.delete(f"/reservations/{rid}", params={"quantity": 1})
    assert (r.json()["status"], r.json()["quantity"]) == ("cancelled", 1)
    s = client.get("/stock/1").json()
    assert (s["available"], s["reserved"], s["consumed"]) == (10, 0, 0)


def test_filtro_por_status(client):
    client.put("/stock/1", json={"available": 10})
    rid = _reserve(client, 1).json()["id"]
    _reserve(client, 1)
    client.delete(f"/reservations/{rid}")
    assert len(client.get("/reservations", params={"status": "cancelled"}).json()) == 1
    assert len(client.get("/reservations", params={"status": "active"}).json()) == 1
    assert len(client.get("/reservations", params={"status": "confirmed"}).json()) == 0
    assert client.get("/reservations", params={"status": "bogus"}).status_code == 422


def test_contrato_openapi():
    schema = app.openapi()
    assert "delete" in schema["paths"]["/reservations/{reservation_id}"]
    params = schema["paths"]["/reservations"]["get"]["parameters"]
    status_param = next(p for p in params if p["name"] == "status")
    assert status_param["required"] is False
    enum = status_param["schema"]["anyOf"][0]["enum"]
    assert set(enum) == {"active", "confirmed", "cancelled"}
