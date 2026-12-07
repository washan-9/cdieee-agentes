from fastapi.testclient import TestClient
from app.main import app, reset_state

reset_state()
c = TestClient(app)

def adj(**kw):
    d = {"product_id": 1, "delta": -2, "user": "ana", "reason": "merma por rotura"}
    d.update(kw)
    return d

# 1
print("no reason", c.post("/adjustments", json={"product_id": 1, "delta": 1, "user": "a"}).status_code)
print("short reason", c.post("/adjustments", json=adj(reason="  abc  ")).status_code)
print("delta 0", c.post("/adjustments", json=adj(delta=0)).status_code)
r = c.post("/adjustments", json=adj(reason="   merma  "))
print("strip", repr(r.json()["reason"]))

# 2
print("self approve", c.post("/adjustments/1/approve", json={"approver": "ana"}).status_code,
      c.post("/adjustments/1/approve", json={"approver": "ana"}).json())
print("unchanged", c.get("/adjustments/1").json()["status"])
print("self reject", c.post("/adjustments/1/reject", json={"approver": "ana"}).status_code)

# 3-5
reset_state()
for i, (u, p, d) in enumerate([("ana", 1, "2026-01-10T09:00:00"), ("luis", 2, "2026-01-10T09:00:00"),
                               ("ana", 2, "2026-01-11T09:00:00"), ("ana", 1, "2026-01-12T09:00:00")]):
    c.post("/adjustments", json=adj(user=u, product_id=p, created_at=d))
print("order", [a["id"] for a in c.get("/adjustments").json()])
print("filter user", [a["id"] for a in c.get("/adjustments", params={"user": "ana"}).json()])
print("filter prod", [a["id"] for a in c.get("/adjustments", params={"product_id": 2}).json()])
print("date range", [a["id"] for a in c.get("/adjustments", params={"date_from": "2026-01-10", "date_to": "2026-01-11"}).json()])
print("bad range", c.get("/adjustments", params={"date_from": "2026-01-12", "date_to": "2026-01-10"}).status_code)
print("bad date", c.get("/adjustments", params={"date_from": "10-01-2026"}).status_code)
print("limit 0", c.get("/adjustments", params={"limit": 0}).status_code)
print("limit 101", c.get("/adjustments", params={"limit": 101}).status_code)
print("offset -1", c.get("/adjustments", params={"offset": -1}).status_code)
print("page", [a["id"] for a in c.get("/adjustments", params={"limit": 2, "offset": 1}).json()])
print("bad status", c.get("/adjustments", params={"status": "x"}).status_code)
print("status filter", [a["id"] for a in c.get("/adjustments", params={"status": "pending"}).json()])
