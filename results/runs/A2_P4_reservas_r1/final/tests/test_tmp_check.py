import json

from app.main import app


def test_dump():
    schema = app.openapi()
    params = schema["paths"]["/reservations"]["get"]["parameters"]
    print(json.dumps(params, indent=2))
    print(json.dumps(schema["paths"]["/reservations/{reservation_id}"]["delete"], indent=2))
    assert False
