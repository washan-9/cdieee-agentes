"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def test_fijar_cantidad(client):
    r = client.put("/stock/1/lima", json={"quantity": 5})
    assert r.status_code == 200
    assert r.json() == {"product_id": 1, "warehouse": "lima", "quantity": 5}


def test_reemplazar_cantidad(client):
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/1/lima", json={"quantity": 8})
    assert client.get("/stock/1").json()[0]["quantity"] == 8


def test_stock_por_producto(client):
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/1/cusco", json={"quantity": 3})
    client.put("/stock/2/lima", json={"quantity": 7})
    r = client.get("/stock/1")
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_listar_todo(client):
    client.put("/stock/1/lima", json={"quantity": 5})
    client.put("/stock/2/lima", json={"quantity": 7})
    assert len(client.get("/stock").json()) == 2
