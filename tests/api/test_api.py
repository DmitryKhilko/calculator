"""Контракт REST проверяется через настоящий ASGI-обработчик."""

import pytest
from fastapi.testclient import TestClient

from calculator.main import create_app
from tests.spec_data import scenario_examples

ADD = scenario_examples("add.feature", "AC-CALC-ADD-001")
SUB = scenario_examples("subtract.feature", "AC-CALC-SUB-001")
INVALID = scenario_examples("acceptance.feature", "AC-CALC-001")
INVALID_REQUESTS = scenario_examples("acceptance.feature", "AC-CALC-002")


# trace-unit: code:tests.api.client | implements: AR-CALC-001 ADR-001
@pytest.fixture
def client():
    with TestClient(create_app()) as test_client:
        yield test_client


# trace-unit: test:api.test_add | verifies: AR-CALC-001 FR-CALC-ADD-001 DR-CALC-002 | acceptance: AC-CALC-ADD-001
@pytest.mark.parametrize("example", ADD, ids=[x["case"] for x in ADD])
def test_add(client, example):
    response = client.post("/api/v1/calculate", json={
        "operation": "add", "left": example["left"], "right": example["right"]
    })
    assert response.status_code == 200
    assert response.json() == {"result": example["result"]}


# trace-unit: test:api.test_subtract | verifies: AR-CALC-001 FR-CALC-SUB-001 DR-CALC-002 | acceptance: AC-CALC-SUB-001
@pytest.mark.parametrize("example", SUB, ids=[x["case"] for x in SUB])
def test_subtract(client, example):
    response = client.post("/api/v1/calculate", json={
        "operation": "subtract", "left": example["left"], "right": example["right"]
    })
    assert response.status_code == 200
    assert response.json() == {"result": example["result"]}


# trace-unit: test:api.test_bad_operand | verifies: FR-CALC-002 FR-CALC-004 DR-CALC-002 NFR-002 | acceptance: AC-CALC-001
@pytest.mark.parametrize("example", INVALID, ids=[x["case"] for x in INVALID])
def test_bad_operand(client, example):
    response = client.post("/api/v1/calculate", json={
        "operation": "add", "left": example["left"], "right": "2"
    })
    assert response.status_code == 422
    body = response.json()
    assert set(body) == {"error"}
    assert body["error"]["code"] == "validation_error"
    assert set(body["error"]["fields"]) == {"left"}
    assert body["error"]["message"] == "Проверьте введённые данные."
    assert body["error"]["fields"]["left"] == "Введите число: до 12 целых и до 6 дробных цифр."


# trace-unit: test:api.test_bad_request | verifies: FR-CALC-002 FR-CALC-004 DR-CALC-001 DR-CALC-002 NFR-002 CON-001 | acceptance: AC-CALC-002
@pytest.mark.parametrize("example", INVALID_REQUESTS, ids=[x["case"] for x in INVALID_REQUESTS])
def test_bad_request(client, example):
    response = client.post("/api/v1/calculate", content=example["body"],
                           headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    body = response.json()
    assert set(body) == {"error"}
    assert set(body["error"]) == {"code", "message", "fields"}
    assert body["error"]["code"] == "validation_error"
    assert example["field"] in body["error"]["fields"]
    assert "input" not in body["error"]


# trace-unit: test:api.test_no_input_leak | verifies: FR-CALC-004 NFR-002 NFR-003 ADR-005 | acceptance: AC-CALC-002
def test_no_input_leak(client):
    marker = "SECRET_TEST_MARKER_INVALID"
    response = client.post("/api/v1/calculate", json={"operation":"add", "left":marker, "right":"1"})
    assert response.status_code == 422
    assert marker not in response.text
    assert "Traceback" not in response.text


# trace-unit: test:api.test_health_and_independent_requests | verifies: AR-001 NFR-005 NFR-003 BR-005 CON-004 | acceptance: AC-CALC-007
def test_health_and_independent_requests(client):
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
    first = client.post("/api/v1/calculate", json={"operation":"add", "left":"7", "right":"2"})
    second = client.post("/api/v1/calculate", json={"operation":"subtract", "left":"1", "right":"5"})
    assert first.json() == {"result": "9"}
    assert second.json() == {"result": "-4"}
    assert not first.cookies and not second.cookies


# trace-unit: test:api.test_openapi | verifies: AR-CALC-001 DR-CALC-001 DR-CALC-002 AR-001
def test_openapi(client):
    schema = client.get("/openapi.json").json()
    assert set(schema["paths"]) == {"/api/v1/calculate", "/api/v1/health"}
    assert set(schema["paths"]["/api/v1/calculate"]["post"]["responses"]) >= {"200","422"}
    request = schema["components"]["schemas"]["CalculationRequest"]
    assert set(request["required"]) == {"operation","left","right"}
    assert request["additionalProperties"] is False
    assert request["properties"]["left"]["type"] == "string"


# trace-unit: test:api.test_unreadable_json | verifies: FR-CALC-002 FR-CALC-004 DR-CALC-002 AR-CALC-001 | acceptance: AC-CALC-002
@pytest.mark.parametrize("payload", [b'\xff', b'9' * 5000], ids=["invalid-encoding", "oversized-number"])
def test_unreadable_json(client, payload):
    response = client.post("/api/v1/calculate", content=payload,
                           headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert response.json() == {"error": {
        "code": "validation_error",
        "message": "Проверьте введённые данные.",
        "fields": {"request": "Проверьте структуру JSON-запроса."},
    }}
