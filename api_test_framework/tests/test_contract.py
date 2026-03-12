from __future__ import annotations

import json

from api_test_framework.src.client import ApiResponse, CostCenterClient
from api_test_framework.src.models import CostCenterResponse


def test_get_cost_center_by_login_contract(monkeypatch):
    client = CostCenterClient(base_url="https://example.com/costcenter", api_key="dummy")

    def fake_get(self, query):
        assert query == {"loginID": "john.doe"}
        return ApiResponse(200, json.dumps({"cost_center": "123456", "accounting_area": "ABCD"}))

    monkeypatch.setattr(CostCenterClient, "_get", fake_get)

    res = client.get_by_login_id("john.doe")
    parsed = CostCenterResponse.model_validate(res.json())

    assert res.status_code == 200
    assert parsed.cost_center == "123456"


def test_get_cost_center_by_email_contract(monkeypatch):
    client = CostCenterClient(base_url="https://example.com/costcenter", api_key="dummy")

    def fake_get(self, query):
        assert query == {"email": "john.doe@example.com"}
        return ApiResponse(200, json.dumps({"cost_center": "654321", "accounting_area": "WXYZ"}))

    monkeypatch.setattr(CostCenterClient, "_get", fake_get)

    res = client.get_by_email("john.doe@example.com")
    parsed = CostCenterResponse.model_validate(res.json())

    assert res.status_code == 200
    assert parsed.accounting_area == "WXYZ"


def test_unauthorized_error_contract(monkeypatch):
    client = CostCenterClient(base_url="https://example.com/costcenter", api_key="invalid")

    def fake_get(self, query):
        return ApiResponse(401, "Authentication denied. / Invalid Client.")

    monkeypatch.setattr(CostCenterClient, "_get", fake_get)

    res = client.get_by_login_id("john.doe")
    assert res.status_code == 401


def test_user_not_found_is_200_contract(monkeypatch):
    client = CostCenterClient(base_url="https://example.com/costcenter", api_key="dummy")

    def fake_get(self, query):
        return ApiResponse(200, "User not Found")

    monkeypatch.setattr(CostCenterClient, "_get", fake_get)

    res = client.get_by_email("missing@example.com")
    assert res.status_code == 200
    assert "User not Found" in res.text
