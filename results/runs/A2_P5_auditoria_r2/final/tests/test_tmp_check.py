from fastapi.testclient import TestClient

from app.main import app, reset_state


def _adj(**kw):
    d = {"product_id": 1, "delta": -2, "user": "ana", "reason": "merma por rotura"}
    d.update(kw)
    return d


def test_check():
    out = []
    reset_state()
    c = TestClient(app)

    # criterio 1
    out.append(f"reason 4 chars: {c.post('/adjustments', json=_adj(reason='abcd')).status_code}")
    out.append(f"reason 5 chars: {c.post('/adjustments', json=_adj(reason='abcde')).status_code}")
    out.append(f"reason espacios: {c.post('/adjustments', json=_adj(reason='   ab   ')).status_code}")
    out.append(f"reason ausente: {c.post('/adjustments', json={k: v for k, v in _adj().items() if k != 'reason'}).status_code}")
    out.append(f"reason null: {c.post('/adjustments', json=_adj(reason=None)).status_code}")
    out.append(f"delta 0: {c.post('/adjustments', json=_adj(delta=0)).status_code}")
    r = c.post("/adjustments", json=_adj(reason="  merma  "))
    out.append(f"reason guardado: {r.json()['reason']!r} {r.status_code}")

    # criterio 2
    out.append(f"self approve: {c.post('/adjustments/1/approve', json={'approver': 'ana'}).status_code} "
               f"{c.post('/adjustments/1/approve', json={'approver': 'ana'}).json()}")
    out.append(f"estado tras self: {c.get('/adjustments/1').json()['status']}")
    out.append(f"self reject: {c.post('/adjustments/1/reject', json={'approver': 'ana'}).status_code}")
    out.append(f"otro approve: {c.post('/adjustments/1/approve', json={'approver': 'jefe'}).status_code}")
    out.append(f"doble revision: {c.post('/adjustments/1/approve', json={'approver': 'jefe'}).status_code}")

    # criterios 3-5
    reset_state()
    for u, p, d in [("ana", 1, "2026-01-10"), ("luis", 2, "2026-01-11"),
                    ("ana", 2, "2026-01-11"), ("ana", 1, "2026-01-12")]:
        c.post("/adjustments", json=_adj(user=u, product_id=p, created_at=f"{d}T10:00:00"))
    c.post("/adjustments", json=_adj(created_at="2026-01-12T10:00:00+00:00"))
    c.post("/adjustments/1/approve", json={"approver": "jefe"})
    out.append(f"todos: {[(a['id'], a['created_at']) for a in c.get('/adjustments').json()]}")
    out.append(f"user=ana: {[a['id'] for a in c.get('/adjustments', params={'user': 'ana'}).json()]}")
    out.append(f"product=2: {[a['id'] for a in c.get('/adjustments', params={'product_id': 2}).json()]}")
    out.append(f"status=approved: {[a['id'] for a in c.get('/adjustments', params={'status': 'approved'}).json()]}")
    out.append(f"rango incl: {[a['id'] for a in c.get('/adjustments', params={'date_from': '2026-01-11', 'date_to': '2026-01-11'}).json()]}")
    out.append(f"combo: {[a['id'] for a in c.get('/adjustments', params={'user': 'ana', 'product_id': 1, 'date_from': '2026-01-10', 'date_to': '2026-01-12'}).json()]}")
    out.append(f"rango invertido: {c.get('/adjustments', params={'date_from': '2026-01-12', 'date_to': '2026-01-11'}).status_code}")
    out.append(f"fecha mala: {c.get('/adjustments', params={'date_from': '2026/01/12'}).status_code}")
    out.append(f"limit 2: {[a['id'] for a in c.get('/adjustments', params={'limit': 2}).json()]}")
    out.append(f"offset 2: {[a['id'] for a in c.get('/adjustments', params={'limit': 2, 'offset': 2}).json()]}")
    out.append(f"limit 0: {c.get('/adjustments', params={'limit': 0}).status_code}")
    out.append(f"limit 101: {c.get('/adjustments', params={'limit': 101}).status_code}")
    out.append(f"offset -1: {c.get('/adjustments', params={'offset': -1}).status_code}")
    out.append(f"status invalido: {c.get('/adjustments', params={'status': 'x'}).status_code}")
    out.append(f"summary: {c.get('/adjustments/summary').json()}")
    with open("check_out.txt", "w") as f:
        f.write("\n".join(out))
