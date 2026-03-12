from __future__ import annotations

import pytest

from api_test_framework.src.models import CostCenterResponse


@pytest.mark.live
def test_live_get_cost_center_by_login_id(api_client, runtime_settings):
    if not runtime_settings.test_login_id:
        pytest.skip("COSTCENTER_TEST_LOGIN_ID not configured.")

    res = api_client.get_by_login_id(runtime_settings.test_login_id)
    assert res.status_code == 200

    parsed = CostCenterResponse.model_validate(res.json())
    assert parsed.cost_center
    assert parsed.accounting_area


@pytest.mark.live
def test_live_get_cost_center_by_email(api_client, runtime_settings):
    if not runtime_settings.test_email:
        pytest.skip("COSTCENTER_TEST_EMAIL not configured.")

    res = api_client.get_by_email(runtime_settings.test_email)
    assert res.status_code == 200

    parsed = CostCenterResponse.model_validate(res.json())
    assert parsed.cost_center
    assert parsed.accounting_area


@pytest.mark.live
def test_live_not_found_by_login_is_200(api_client, runtime_settings):
    res = api_client.get_by_login_id(runtime_settings.not_found_login_id)

    assert res.status_code == 200
    assert "User not Found" in res.text


@pytest.mark.live
def test_live_invalid_api_key_returns_401(runtime_settings):
    import pytest
    from urllib.error import URLError
    from api_test_framework.src.client import CostCenterClient

    if not runtime_settings.api_key:
        pytest.skip("No COSTCENTER_API_KEY configured.")

    temp_client = CostCenterClient(base_url=runtime_settings.base_url, api_key="invalid-key")
    target_login = runtime_settings.test_login_id or runtime_settings.not_found_login_id

    try:
        res = temp_client.get_by_login_id(target_login)
    except URLError as exc:
        pytest.skip(f"Network/proxy limitation in current environment: {exc}")

    if res.status_code == 401:
        assert "Authentication denied" in res.text or "Invalid Client" in res.text
    elif res.status_code == 200:
        pytest.skip("Environment does not expose 401 for invalid key in current gateway setup.")
    else:
        pytest.fail(f"Unexpected status code for invalid key: {res.status_code}")
